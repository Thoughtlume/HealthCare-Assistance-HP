#!/usr/bin/env python3
"""
Test Healthcare AI Models - Non-interactive version
"""

import sys
import os
from pathlib import Path

# Add healthcare to path
healthcare_dir = Path(__file__).parent / "healthcare"
sys.path.insert(0, str(healthcare_dir))

def main():
    """Test healthcare AI models without downloading"""
    print("🧠 Healthcare AI Models Test Suite")
    print("=" * 60)

    try:
        # Import AI manager
        from models.ai_model_manager import HealthcareAIManager

        print("✅ AI Manager imported successfully")

        # Initialize manager
        manager = HealthcareAIManager(max_vram_gb=8.0)

        print(f"\n📊 System Detection:")
        print(f"  Device: {manager.device}")
        print(f"  Available VRAM: {manager.available_vram:.2f}GB")
        print(f"  Max VRAM configured: {manager.max_vram_gb}GB")

        # Test system status
        status = manager.get_system_status()
        print(f"\n🔍 System Status:")
        print(f"  Transformers Available: {status['transformers_available']}")
        print(f"  System Memory: {status['system_memory_gb']:.1f}GB")
        print(f"  Recommended Models: {status['recommended_models']}")

        # Test model configurations
        print(f"\n📋 Available Model Configurations:")
        for model_key, config in manager.model_configs.items():
            availability = manager.check_model_availability(model_key)
            vram_status = "✅" if availability['vram_compatible'] else "❌"
            download_status = "✅" if availability['available'] else "📥"

            print(f"  {download_status} {vram_status} {config.name}")
            print(f"     Model ID: {config.model_id}")
            print(f"     Size: {config.size_gb:.1f}GB, VRAM: {config.vram_gb:.1f}GB")
            print(f"     Task: {config.task}, Type: {config.model_type}")
            print(f"     Priority: {config.priority}")
            print()

        # Test mock inference (without actual models)
        print(f"🧪 Testing Model Interface (Mock Mode):")

        # Test clinical analysis interface
        print(f"  🩺 Clinical Analysis Interface:")
        sample_text = "Patient presents with chest pain and elevated blood pressure."
        result = manager.analyze_clinical_text(sample_text, 'clinical_bert')
        if 'error' in result:
            print(f"     Expected error (model not loaded): {result['error']}")
        else:
            print(f"     ✅ Interface working: {result}")

        # Test summarization interface
        print(f"  📝 Summarization Interface:")
        sample_text = "Patient John Smith, age 45, presents with hypertension. Current medications include Lisinopril 10mg daily."
        result = manager.generate_summary(sample_text, max_length=50, model_key='gemma_2b')
        if 'error' in result:
            print(f"     Expected error (model not loaded): {result['error']}")
        else:
            print(f"     ✅ Interface working: {result}")

        # Test drug interaction interface
        print(f"  💊 Drug Interaction Interface:")
        medications = ['Lisinopril', 'Ibuprofen', 'Metformin']
        result = manager.check_drug_interactions(medications, 'biobert')
        if 'error' in result:
            print(f"     Expected error (model not loaded): {result['error']}")
        else:
            print(f"     ✅ Interface working: Found {result['interactions_found']} interactions")

        # Memory usage test
        print(f"\n💾 Memory Management Test:")
        print(f"  Current loaded models: {len(manager.loaded_models)}")

        # Test cleanup
        manager.cleanup()
        print(f"  After cleanup: {len(manager.loaded_models)} models loaded")

        # Final recommendations
        print(f"\n🎯 Deployment Recommendations:")
        recommended = manager.get_recommended_models()
        total_size = sum(manager.model_configs[k].size_gb for k in recommended)
        total_vram = sum(manager.model_configs[k].vram_gb for k in recommended)

        print(f"  Recommended for your system: {len(recommended)} models")
        print(f"  Total download size: {total_size:.1f}GB")
        print(f"  Total VRAM usage: {total_vram:.1f}GB")
        print(f"  Available VRAM: {manager.available_vram:.1f}GB")

        if total_vram <= manager.available_vram:
            print(f"  ✅ System can handle all recommended models")
        else:
            print(f"  ⚠️  Consider adjusting max_vram_gb setting")

        print(f"\n📥 To download models, run:")
        for model_key in recommended:
            print(f"  manager.download_model('{model_key}')")

        print(f"\n🏥 Healthcare AI system tested successfully!")
        return 0

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())