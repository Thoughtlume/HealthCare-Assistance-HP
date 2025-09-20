#!/usr/bin/env python3
"""
Healthcare AI Models Download Script
Downloads and tests healthcare AI models for local deployment
"""

import sys
import os
from pathlib import Path

# Add healthcare to path
healthcare_dir = Path(__file__).parent / "healthcare"
sys.path.insert(0, str(healthcare_dir))

def main():
    """Download and test healthcare AI models"""
    print("🧠 Healthcare AI Models Download & Test")
    print("=" * 60)

    try:
        # Check if we're in virtual environment
        if 'healthcare_env' not in sys.executable:
            print("⚠️  This script should be run in the healthcare virtual environment")
            print("Run: source healthcare_env/bin/activate")
            print("Then: python download_healthcare_models.py")
            return 1

        # Import AI manager
        from models.ai_model_manager import HealthcareAIManager, test_ai_manager

        print("✅ AI Manager imported successfully")

        # Test system capabilities
        print("\n🔍 Testing System Capabilities...")
        manager = test_ai_manager()

        print("\n📊 System Status:")
        status = manager.get_system_status()
        for key, value in status.items():
            if not key.endswith('_status'):
                print(f"  {key}: {value}")

        print("\n📥 Recommended Models for Download:")
        recommended = manager.get_recommended_models()
        for model_key in recommended:
            config = manager.model_configs[model_key]
            print(f"  ✓ {config.name} ({config.size_gb:.1f}GB)")

        # Download models if user confirms
        print(f"\n🚀 Download Models? (Total: ~{sum(manager.model_configs[k].size_gb for k in recommended):.1f}GB)")
        response = input("Continue? (y/N): ").strip().lower()

        if response in ['y', 'yes']:
            print("\n📥 Downloading models...")

            for model_key in recommended:
                config = manager.model_configs[model_key]
                print(f"\n⬇️  Downloading {config.name}...")

                if manager.download_model(model_key):
                    print(f"  ✅ {config.name} downloaded successfully")

                    # Test loading
                    print(f"  🧪 Testing model loading...")
                    if manager.load_model(model_key):
                        print(f"  ✅ {config.name} loaded successfully")

                        # Test functionality
                        if config.task == 'clinical_analysis':
                            result = manager.analyze_clinical_text(
                                "Patient presents with chest pain and shortness of breath.",
                                model_key
                            )
                            print(f"  🔬 Clinical analysis test: {'✅ Pass' if 'error' not in result else '❌ Fail'}")

                        elif config.task == 'summarization':
                            result = manager.generate_summary(
                                "Patient John Smith, age 45, presents with hypertension and diabetes. Current medications include Lisinopril and Metformin.",
                                max_length=50,
                                model_key=model_key
                            )
                            print(f"  📝 Summary test: {'✅ Pass' if 'error' not in result else '❌ Fail'}")
                            if 'summary' in result:
                                print(f"     Summary: {result['summary'][:100]}...")

                        # Unload to save memory
                        manager.unload_model(model_key)
                    else:
                        print(f"  ❌ Failed to load {config.name}")
                else:
                    print(f"  ❌ Failed to download {config.name}")

            print("\n🎉 Model download and testing complete!")

        else:
            print("📋 Models not downloaded. You can download them later using:")
            print("  manager.download_model('clinical_bert')")
            print("  manager.download_model('gemma_2b')")

        # Final status
        print("\n📊 Final Status:")
        for model_key in recommended:
            availability = manager.check_model_availability(model_key)
            status_icon = "✅" if availability['available'] else "❌"
            print(f"  {status_icon} {manager.model_configs[model_key].name}")

        # Cleanup
        manager.cleanup()

        print("\n🏥 Healthcare AI system ready for deployment!")
        return 0

    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure you're in the healthcare virtual environment:")
        print("  source healthcare_env/bin/activate")
        return 1

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())