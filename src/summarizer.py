import logging
import torch
import os
import gc
from PyQt6.QtCore import QObject, pyqtSignal
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from huggingface_hub import login
from .model_manager import ModelDownloader
from .model_manager_enhanced import SmartModelManager, OperationMode


class SummarizationWorker(QObject):
    summary_ready = pyqtSignal(str)

    def __init__(self, model_name="google/gemma-3-1b-it", device="cuda", smart_manager=None):
        super().__init__()
        self.model_name = model_name
        self.device = device
        self.model = None
        self.tokenizer = None
        self.accumulated_transcript = ""
        self.model_downloader = ModelDownloader()
        self.smart_manager = smart_manager
        self.is_loading = False

        # Token limits for chunking
        self.max_input_tokens = 3000  # Safe limit for Gemma
        self.chunk_overlap_tokens = 200  # Overlap between chunks
        self.max_transcript_chars = 12000  # ~3000 tokens

    def load_model(self):
        logging.info(f"Loading Gemma model '{self.model_name}' with 4-bit quantization...")

        # Set up HuggingFace authentication
        try:
            hf_token = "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"
            login(token=hf_token, add_to_git_credential=True)
            logging.info("HuggingFace authentication successful")
        except Exception as auth_error:
            logging.warning(f"HuggingFace authentication failed: {auth_error}")

        try:
            # Configure 4-bit quantization for memory efficiency
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4"
            )

            # Check for cached model
            model_key = self.model_name.replace("/", "_")
            cache_dir = None
            if self.model_downloader.check_model_exists(model_key):
                cache_dir = str(self.model_downloader.get_model_path(model_key))

            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                cache_dir=cache_dir
            )
            # Fix problematic pad token - Gemma uses pad_token_id=0 which causes CUDA assertion
            if self.tokenizer.pad_token is None or self.tokenizer.pad_token_id == 0:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                logging.info(f"Fixed pad token from ID 0 to eos token ID {self.tokenizer.pad_token_id}")

            # Load model with quantization
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                quantization_config=quantization_config,
                device_map="cuda" if self.device == "cuda" else "cpu",
                trust_remote_code=True,
                cache_dir=cache_dir
            )

            logging.info("Gemma model loaded successfully with 4-bit quantization.")
        except Exception as e:
            logging.error(f"Failed to load Gemma model: {e}")
            # Fallback to CPU if CUDA fails
            try:
                self.device = "cpu"
                logging.info("Attempting to load model on CPU...")
                model_key = self.model_name.replace("/", "_")
                cache_dir = None
                if self.model_downloader.check_model_exists(model_key):
                    cache_dir = str(self.model_downloader.get_model_path(model_key))

                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name,
                    cache_dir=cache_dir
                )
                # Fix problematic pad token for CPU fallback too
                if self.tokenizer.pad_token is None or self.tokenizer.pad_token_id == 0:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                    logging.info(f"Fixed pad token from ID 0 to eos token ID {self.tokenizer.pad_token_id}")

                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    device_map="cpu",
                    dtype=torch.float32,
                    trust_remote_code=True,
                    cache_dir=cache_dir
                )
                logging.info("Gemma model loaded successfully on CPU.")
            except Exception as e_cpu:
                logging.error(f"Failed to load Gemma model on CPU as well: {e_cpu}")

    def accumulate_transcript(self, text):
        """Accumulate transcript text for later summarization with length management"""
        self.accumulated_transcript += text + " "

        # Check if transcript is getting too long
        if len(self.accumulated_transcript) > self.max_transcript_chars * 1.5:
            # Keep only the most recent part to prevent memory issues
            words = self.accumulated_transcript.split()
            # Keep last 75% of content
            keep_count = int(len(words) * 0.75)
            self.accumulated_transcript = " ".join(words[-keep_count:])
            logging.info(f"Trimmed transcript to {len(self.accumulated_transcript)} characters")

    def generate_meeting_minutes(self):
        """Generate meeting minutes from accumulated transcript with chunking support"""
        if self.model is None or self.tokenizer is None:
            logging.error("Model not loaded for summarization")
            self.summary_ready.emit("Error: Summarization model not loaded")
            return

        if not self.accumulated_transcript.strip():
            logging.warning("No transcript content to summarize")
            self.summary_ready.emit("No content available for summarization.")
            return

        try:
            # Switch to summarization mode if using smart manager
            if self.smart_manager:
                self.smart_manager.switch_mode(OperationMode.SUMMARIZING)

            clean_transcript = self.accumulated_transcript.strip()
            logging.info(f"Starting summarization of {len(clean_transcript)} characters")

            # Check if we need to chunk the transcript
            if len(clean_transcript) > self.max_transcript_chars:
                summary = self._generate_chunked_summary(clean_transcript)
            else:
                summary = self._generate_single_summary(clean_transcript)

            if summary:
                self.summary_ready.emit(summary)
                logging.info("Meeting minutes generated successfully")
            else:
                self.summary_ready.emit("Unable to generate meaningful meeting minutes from the provided transcript.")

        except Exception as e:
            logging.error(f"Summarization failed: {e}")
            self.summary_ready.emit(f"Summarization error: {str(e)}")

    def _generate_chunked_summary(self, transcript):
        """Generate summary by processing transcript in chunks"""
        logging.info("Using chunked summarization for long transcript")

        # Split transcript into manageable chunks
        chunks = self._split_transcript_into_chunks(transcript)
        chunk_summaries = []

        for i, chunk in enumerate(chunks):
            logging.info(f"Processing chunk {i+1}/{len(chunks)}")
            try:
                summary = self._generate_single_summary(chunk, is_chunk=True)
                if summary:
                    chunk_summaries.append(summary)
            except Exception as e:
                logging.error(f"Failed to summarize chunk {i+1}: {e}")
                continue

        if not chunk_summaries:
            return None

        # Combine chunk summaries into final summary
        if len(chunk_summaries) == 1:
            return chunk_summaries[0]
        else:
            combined_text = "\n\n".join(chunk_summaries)
            return self._generate_final_summary(combined_text)

    def _split_transcript_into_chunks(self, transcript):
        """Split transcript into chunks with overlap"""
        words = transcript.split()
        chunk_size = self.max_transcript_chars // 4  # Characters per chunk
        chunks = []

        i = 0
        while i < len(words):
            # Calculate words for this chunk
            chunk_words = []
            char_count = 0

            # Add words until we reach character limit
            while i < len(words) and char_count < chunk_size:
                word = words[i]
                if char_count + len(word) + 1 > chunk_size and chunk_words:
                    break
                chunk_words.append(word)
                char_count += len(word) + 1
                i += 1

            if chunk_words:
                chunks.append(" ".join(chunk_words))

                # Add overlap for continuity (backtrack a bit)
                if i < len(words):
                    overlap_words = min(50, len(chunk_words) // 4)  # 25% overlap
                    i -= overlap_words

        return chunks

    def _generate_single_summary(self, text, is_chunk=False):
        """Generate summary for a single text segment"""
        prompt_type = "key points" if is_chunk else "professional meeting minutes"
        prompt = f"""Summarize this meeting transcript into {prompt_type}:

{text}

Summary:"""

        return self._perform_summarization(prompt)

    def _generate_final_summary(self, combined_summaries):
        """Generate final summary from chunk summaries"""
        prompt = f"""Combine these meeting summary points into comprehensive meeting minutes:

{combined_summaries}

Final Meeting Minutes:"""

        return self._perform_summarization(prompt)

    def _perform_summarization(self, prompt):
        """Core summarization logic with error handling"""
        try:
            # Tokenize with safety checks - avoid padding to prevent zero tokens
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=self.max_input_tokens,
                padding=False,    # Don't pad to avoid zero tokens that cause CUDA assertion
                add_special_tokens=True
            )

            # Validate token IDs
            input_ids = inputs['input_ids']
            vocab_size = len(self.tokenizer)

            # Check for invalid token IDs including zeros
            if torch.any(input_ids >= vocab_size) or torch.any(input_ids <= 0):
                logging.error(f"Invalid token IDs detected: min={input_ids.min()}, max={input_ids.max()}, vocab_size={vocab_size}")
                # Filter out problematic tokens
                valid_mask = (input_ids > 0) & (input_ids < vocab_size)
                if not torch.any(valid_mask):
                    logging.error("No valid tokens found in input")
                    self.summary_ready.emit("Error: No valid characters in transcript for summarization")
                    return

                # Keep only valid tokens
                input_ids = input_ids[valid_mask].unsqueeze(0)
                inputs['input_ids'] = input_ids

                # Update attention mask to match
                if 'attention_mask' in inputs:
                    inputs['attention_mask'] = torch.ones_like(input_ids)

            # Ensure no zero tokens that cause CUDA assertion
            if torch.any(input_ids == 0):
                logging.warning("Detected zero tokens, filtering them out")
                # Replace zeros with unk token ID
                unk_token_id = self.tokenizer.unk_token_id if self.tokenizer.unk_token_id is not None else 1
                input_ids = torch.where(input_ids == 0, unk_token_id, input_ids)
                inputs['input_ids'] = input_ids

            if self.device == "cuda":
                inputs = {k: v.cuda() for k, v in inputs.items()}

            # Generate summary with enhanced error handling
            with torch.no_grad():
                outputs = None
                try:
                    # Ensure pad token ID is valid (not zero or negative)
                    pad_token_id = self.tokenizer.pad_token_id
                    if pad_token_id is None or pad_token_id <= 0:
                        pad_token_id = self.tokenizer.eos_token_id

                    outputs = self.model.generate(
                        input_ids=inputs['input_ids'],
                        attention_mask=inputs.get('attention_mask'),
                        max_new_tokens=256,  # Reduced token count
                        temperature=0.3,     # Lower temperature for stability
                        do_sample=True,
                        pad_token_id=pad_token_id,
                        eos_token_id=self.tokenizer.eos_token_id,
                        repetition_penalty=1.1,
                        no_repeat_ngram_size=3,
                        use_cache=True
                    )

                except RuntimeError as cuda_error:
                    error_msg = str(cuda_error).lower()
                    if any(keyword in error_msg for keyword in ["device-side assert", "cuda", "out of memory"]):
                        logging.error(f"CUDA error in summarization: {cuda_error}")

                        # Force GPU cleanup
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()
                            torch.cuda.synchronize()

                        # Emergency fallback to CPU
                        try:
                            if self.smart_manager:
                                self.smart_manager.emergency_cleanup()
                                # Move model to CPU
                                self.model = self.model.cpu()
                                self.device = "cpu"
                            else:
                                # Direct CPU fallback
                                self.model = self.model.cpu()
                                self.device = "cpu"

                            inputs_cpu = {k: v.cpu() for k, v in inputs.items()}

                            outputs = self.model.generate(
                                input_ids=inputs_cpu['input_ids'],
                                attention_mask=inputs_cpu.get('attention_mask'),
                                max_new_tokens=256,
                                temperature=0.3,
                                do_sample=True,
                                pad_token_id=pad_token_id,
                                eos_token_id=self.tokenizer.eos_token_id,
                                use_cache=True
                            )
                            logging.info("Successfully recovered with CPU summarization")

                        except Exception as recovery_error:
                            logging.error(f"CPU recovery failed: {recovery_error}")
                            return None
                    else:
                        logging.error(f"Non-CUDA runtime error in summarization: {cuda_error}")
                        return None

                except Exception as general_error:
                    logging.error(f"Unexpected summarization error: {general_error}")
                    return None

            if outputs is None:
                return None

            # Decode the generated summary
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Extract the summary part
            summary_markers = ["Summary:", "Meeting Minutes:", "Final Meeting Minutes:"]
            summary = generated_text

            for marker in summary_markers:
                if marker in generated_text:
                    parts = generated_text.split(marker)
                    if len(parts) > 1:
                        summary = parts[-1].strip()
                        break

            # Clean up the summary
            if summary and len(summary.strip()) > 10:
                return summary.strip()
            else:
                logging.warning("Generated summary too short or empty")
                return None

        except Exception as e:
            logging.error(f"Summary generation failed: {e}")
            return None

    def clear_transcript(self):
        """Clear accumulated transcript"""
        self.accumulated_transcript = ""

    def unload_model(self):
        """Unload model to free VRAM"""
        if self.model is not None:
            del self.model
            self.model = None
        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        logging.info("Gemma model unloaded to free VRAM")