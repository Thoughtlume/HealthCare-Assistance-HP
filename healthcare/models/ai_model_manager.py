#!/usr/bin/env python3
"""
Healthcare AI Model Manager
Manages loading and inference of healthcare AI models locally
"""

import os
import torch
import logging
import psutil
from pathlib import Path
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass
import threading
import time

try:
    from transformers import (
        AutoTokenizer, AutoModel, AutoModelForCausalLM,
        pipeline, BitsAndBytesConfig
    )
    from huggingface_hub import hf_hub_download, snapshot_download
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

@dataclass
class ModelConfig:
    """Configuration for healthcare AI models"""
    name: str
    model_id: str
    model_type: str  # 'bert', 'llm', 'classification'
    task: str  # 'clinical_analysis', 'drug_interaction', 'summarization'
    size_gb: float
    vram_gb: float
    quantizable: bool = True
    priority: int = 1  # 1=high, 2=medium, 3=low

class HealthcareAIManager:
    """Manages healthcare AI models for local deployment"""

    def __init__(self, models_dir: str = None, max_vram_gb: float = 8.0):
        self.models_dir = Path(models_dir) if models_dir else Path(__file__).parent
        self.models_dir.mkdir(exist_ok=True)

        self.max_vram_gb = max_vram_gb
        self.loaded_models = {}
        self.model_configs = self._init_model_configs()

        # Setup logging
        self.logger = logging.getLogger("HealthcareAIManager")

        # Check system capabilities
        self.device = self._detect_device()
        self.available_vram = self._get_available_vram()

        self.logger.info(f"Initialized Healthcare AI Manager on {self.device}")
        self.logger.info(f"Available VRAM: {self.available_vram:.2f}GB")

        # Thread locks for model loading
        self._model_lock = threading.Lock()

    def _init_model_configs(self) -> Dict[str, ModelConfig]:
        """Initialize configuration for healthcare models"""
        return {
            'clinical_bert': ModelConfig(
                name='Bio+Clinical BERT',
                model_id='emilyalsentzer/Bio_ClinicalBERT',
                model_type='bert',
                task='clinical_analysis',
                size_gb=0.44,
                vram_gb=2.5,
                priority=1
            ),
            'biobert': ModelConfig(
                name='BioBERT',
                model_id='dmis-lab/biobert-base-cased-v1.1',
                model_type='bert',
                task='drug_interaction',
                size_gb=0.44,
                vram_gb=2.5,
                priority=2
            ),
            'gemma_2b': ModelConfig(
                name='Gemma 2B Instruct',
                model_id='google/gemma-2-2b-it',
                model_type='llm',
                task='summarization',
                size_gb=4.5,
                vram_gb=5.0,
                priority=1
            ),
            'gemma_3n_e2b': ModelConfig(
                name='Gemma 3n-E2B Multimodal',
                model_id='google/gemma-3n-E2B-it-litert-lm',
                model_type='llm',
                task='multimodal_reasoning',
                size_gb=6.0,  # Estimated with quantization
                vram_gb=8.5,  # Requires careful optimization for 8GB
                priority=2,
                quantizable=True
            ),
            'gemma_9b': ModelConfig(
                name='Gemma 9B Instruct',
                model_id='google/gemma-2-9b-it',
                model_type='llm',
                task='advanced_reasoning',
                size_gb=18.0,
                vram_gb=18.0,
                priority=3
            )
        }

    def _detect_device(self) -> str:
        """Detect best available device for inference"""
        if not TRANSFORMERS_AVAILABLE:
            return "cpu"

        if torch.cuda.is_available():
            return "cuda"
        elif torch.backends.mps.is_available():
            return "mps"
        else:
            return "cpu"

    def _get_available_vram(self) -> float:
        """Get available VRAM in GB"""
        if self.device == "cuda":
            try:
                total_memory = torch.cuda.get_device_properties(0).total_memory
                return total_memory / (1024**3)  # Convert to GB
            except:
                return 8.0  # Default assumption
        elif self.device == "mps":
            # For Apple Silicon, estimate based on system RAM
            total_ram = psutil.virtual_memory().total / (1024**3)
            return min(total_ram * 0.5, 16.0)  # Conservative estimate
        else:
            return 0.0  # CPU only

    def get_recommended_models(self) -> List[str]:
        """Get list of models that can fit in available VRAM"""
        recommended = []
        total_vram = 0

        # Sort by priority
        sorted_models = sorted(
            self.model_configs.items(),
            key=lambda x: x[1].priority
        )

        for model_key, config in sorted_models:
            if total_vram + config.vram_gb <= self.max_vram_gb:
                recommended.append(model_key)
                total_vram += config.vram_gb

        return recommended

    def check_model_availability(self, model_key: str) -> Dict[str, Any]:
        """Check if model is available locally or needs download"""
        if model_key not in self.model_configs:
            return {'available': False, 'error': 'Unknown model'}

        config = self.model_configs[model_key]
        model_path = self.models_dir / model_key

        # Check if model is already downloaded
        local_available = model_path.exists() and any(model_path.iterdir())

        # Check VRAM requirements
        vram_ok = config.vram_gb <= self.available_vram

        return {
            'available': local_available,
            'vram_compatible': vram_ok,
            'model_path': str(model_path),
            'size_gb': config.size_gb,
            'required_vram_gb': config.vram_gb,
            'available_vram_gb': self.available_vram
        }

    def download_model(self, model_key: str, force_download: bool = False) -> bool:
        """Download model from Hugging Face"""
        if not TRANSFORMERS_AVAILABLE:
            self.logger.error("Transformers library not available")
            return False

        if model_key not in self.model_configs:
            self.logger.error(f"Unknown model: {model_key}")
            return False

        config = self.model_configs[model_key]
        model_path = self.models_dir / model_key

        # Check if already downloaded
        if not force_download and model_path.exists():
            if any(model_path.iterdir()):
                self.logger.info(f"Model {config.name} already downloaded")
                return True

        try:
            self.logger.info(f"Downloading {config.name} ({config.size_gb:.1f}GB)...")

            # Create model directory
            model_path.mkdir(exist_ok=True)

            # Download model files
            snapshot_download(
                repo_id=config.model_id,
                local_dir=str(model_path),
                local_dir_use_symlinks=False
            )

            self.logger.info(f"Successfully downloaded {config.name}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to download {config.name}: {e}")
            return False

    def load_model(self, model_key: str, quantize: bool = True) -> bool:
        """Load model into memory for inference"""
        if not TRANSFORMERS_AVAILABLE:
            self.logger.error("Transformers library not available")
            return False

        with self._model_lock:
            # Check if already loaded
            if model_key in self.loaded_models:
                self.logger.info(f"Model {model_key} already loaded")
                return True

            if model_key not in self.model_configs:
                self.logger.error(f"Unknown model: {model_key}")
                return False

            config = self.model_configs[model_key]
            model_path = self.models_dir / model_key

            # Check if model is downloaded
            if not model_path.exists():
                self.logger.warning(f"Model {model_key} not found locally, downloading...")
                if not self.download_model(model_key):
                    return False

            try:
                self.logger.info(f"Loading {config.name}...")

                # Configure quantization if requested and available
                model_kwargs = {'device_map': 'auto'}

                if quantize and config.quantizable and self.device in ['cuda', 'mps']:
                    try:
                        quantization_config = BitsAndBytesConfig(
                            load_in_4bit=True,
                            bnb_4bit_compute_dtype=torch.float16
                        )
                        model_kwargs['quantization_config'] = quantization_config
                        self.logger.info("Using 4-bit quantization")
                    except:
                        self.logger.warning("Quantization not available, using full precision")

                # Load tokenizer
                tokenizer = AutoTokenizer.from_pretrained(str(model_path))

                # Load model based on type
                if config.model_type == 'bert':
                    model = AutoModel.from_pretrained(str(model_path), **model_kwargs)
                elif config.model_type == 'llm':
                    model = AutoModelForCausalLM.from_pretrained(str(model_path), **model_kwargs)
                else:
                    self.logger.error(f"Unknown model type: {config.model_type}")
                    return False

                # Store loaded model
                self.loaded_models[model_key] = {
                    'model': model,
                    'tokenizer': tokenizer,
                    'config': config,
                    'pipeline': None
                }

                # Create appropriate pipeline
                if config.task == 'clinical_analysis':
                    pipe = pipeline('feature-extraction', model=model, tokenizer=tokenizer)
                elif config.task == 'summarization':
                    pipe = pipeline('text-generation', model=model, tokenizer=tokenizer)
                elif config.task == 'drug_interaction':
                    pipe = pipeline('feature-extraction', model=model, tokenizer=tokenizer)
                else:
                    pipe = None

                self.loaded_models[model_key]['pipeline'] = pipe

                self.logger.info(f"Successfully loaded {config.name}")
                return True

            except Exception as e:
                self.logger.error(f"Failed to load {config.name}: {e}")
                return False

    def unload_model(self, model_key: str) -> bool:
        """Unload model from memory"""
        with self._model_lock:
            if model_key not in self.loaded_models:
                return True

            try:
                # Clear model from memory
                del self.loaded_models[model_key]

                # Force garbage collection
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()

                self.logger.info(f"Unloaded model {model_key}")
                return True

            except Exception as e:
                self.logger.error(f"Failed to unload {model_key}: {e}")
                return False

    def analyze_clinical_text(self, text: str, model_key: str = 'clinical_bert') -> Dict[str, Any]:
        """Analyze clinical text using BERT models"""
        if model_key not in self.loaded_models:
            if not self.load_model(model_key):
                return {'error': f'Failed to load model {model_key}'}

        try:
            model_info = self.loaded_models[model_key]
            tokenizer = model_info['tokenizer']
            model = model_info['model']

            # Tokenize input
            inputs = tokenizer(text, return_tensors='pt', truncation=True, max_length=512)

            # Get embeddings
            with torch.no_grad():
                outputs = model(**inputs)
                embeddings = outputs.last_hidden_state

            # Simple analysis (can be enhanced with specific clinical NLP logic)
            analysis = {
                'text_length': len(text),
                'tokens_processed': inputs['input_ids'].shape[1],
                'embedding_shape': list(embeddings.shape),
                'model_used': model_key,
                'device': str(next(model.parameters()).device)
            }

            return analysis

        except Exception as e:
            self.logger.error(f"Clinical text analysis failed: {e}")
            return {'error': str(e)}

    def generate_summary(self, text: str, max_length: int = 150, model_key: str = 'gemma_2b') -> Dict[str, Any]:
        """Generate summary using LLM"""
        if model_key not in self.loaded_models:
            if not self.load_model(model_key):
                return {'error': f'Failed to load model {model_key}'}

        try:
            pipeline = self.loaded_models[model_key]['pipeline']

            if not pipeline:
                return {'error': 'No pipeline available for this model'}

            # Create prompt for medical summarization
            prompt = f"Summarize the following medical information concisely:\n\n{text}\n\nSummary:"

            # Generate summary
            result = pipeline(
                prompt,
                max_new_tokens=max_length,
                do_sample=True,
                temperature=0.7,
                pad_token_id=pipeline.tokenizer.eos_token_id
            )

            # Extract generated text
            generated_text = result[0]['generated_text']
            summary = generated_text.replace(prompt, '').strip()

            return {
                'original_text': text,
                'summary': summary,
                'model_used': model_key,
                'tokens_generated': len(summary.split())
            }

        except Exception as e:
            self.logger.error(f"Summary generation failed: {e}")
            return {'error': str(e)}

    def check_drug_interactions(self, medications: List[str], model_key: str = 'biobert') -> Dict[str, Any]:
        """Check drug interactions using BioBERT"""
        if model_key not in self.loaded_models:
            if not self.load_model(model_key):
                return {'error': f'Failed to load model {model_key}'}

        try:
            # Create text for analysis
            med_text = "Patient medications: " + ", ".join(medications)

            # Analyze using clinical BERT
            analysis = self.analyze_clinical_text(med_text, model_key)

            # Simple drug interaction logic (can be enhanced)
            interactions = []
            known_interactions = {
                'warfarin': ['aspirin', 'ibuprofen'],
                'metformin': ['alcohol'],
                'lisinopril': ['nsaids', 'potassium']
            }

            for med1 in medications:
                med1_lower = med1.lower()
                if med1_lower in known_interactions:
                    for med2 in medications:
                        if any(interaction in med2.lower() for interaction in known_interactions[med1_lower]):
                            interactions.append({
                                'drug1': med1,
                                'drug2': med2,
                                'severity': 'moderate',
                                'description': f'Potential interaction between {med1} and {med2}'
                            })

            return {
                'medications': medications,
                'interactions_found': len(interactions),
                'interactions': interactions,
                'model_analysis': analysis
            }

        except Exception as e:
            self.logger.error(f"Drug interaction check failed: {e}")
            return {'error': str(e)}

    def get_system_status(self) -> Dict[str, Any]:
        """Get current system and model status"""
        status = {
            'device': self.device,
            'available_vram_gb': self.available_vram,
            'max_vram_gb': self.max_vram_gb,
            'transformers_available': TRANSFORMERS_AVAILABLE,
            'loaded_models': list(self.loaded_models.keys()),
            'recommended_models': self.get_recommended_models(),
            'system_memory_gb': psutil.virtual_memory().total / (1024**3)
        }

        # Add model-specific status
        for model_key, config in self.model_configs.items():
            availability = self.check_model_availability(model_key)
            status[f'{model_key}_status'] = availability

        return status

    def cleanup(self):
        """Cleanup all loaded models"""
        self.logger.info("Cleaning up AI models...")
        for model_key in list(self.loaded_models.keys()):
            self.unload_model(model_key)

        if torch.cuda.is_available():
            torch.cuda.empty_cache()

# Example usage and testing functions
def test_ai_manager():
    """Test the AI manager functionality"""
    print("🧠 Testing Healthcare AI Manager...")

    # Initialize manager
    manager = HealthcareAIManager(max_vram_gb=8.0)

    # Check system status
    status = manager.get_system_status()
    print(f"Device: {status['device']}")
    print(f"Available VRAM: {status['available_vram_gb']:.2f}GB")
    print(f"Recommended models: {status['recommended_models']}")

    # Test model availability
    for model_key in ['clinical_bert', 'gemma_2b']:
        availability = manager.check_model_availability(model_key)
        print(f"{model_key}: Available={availability['available']}, VRAM OK={availability['vram_compatible']}")

    return manager

if __name__ == "__main__":
    manager = test_ai_manager()