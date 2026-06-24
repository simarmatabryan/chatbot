
import requests
import json
import time

# URL Chatbot
BASE_URL = "http://localhost:5001"

def send_message(message):
    """Kirim pesan ke chatbot dan tampilkan response"""
    print(f"\n{'='*60}")
    print(f"📤 Sending: {message}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": message},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"⏱️  Time: {data.get('time', 'N/A')}")
            print(f"📥 Response:\n{data.get('response', 'No response')}")
        else:
            print(f"❌ Error: HTTP {response.status_code}")
    
    except Exception as e:
        print(f"❌ Connection Error: {e}")
    
    time.sleep(1)

def test_nlp_stages():
    """Test semua tahap NLP processing"""
    
    test_messages = [
        # Stage 1: Greeting
        ("Halo", "Stage 1 - Greeting Recognition"),
        
        # Stage 2: Direct Intent
        ("menu", "Stage 2 - Direct Intent Match"),
        ("beasiswa", "Stage 2 - Direct Intent Match"),
        
        # Stage 3: Database Match (jika ada dataset)
        ("bagaimana cara belajar", "Stage 3 - Database Similarity"),
        
        # Stage 4: Intent Inference
        ("saya stress dengan ujian", "Stage 4 - Intent Inference"),
        ("ingin meningkatkan nilai", "Stage 4 - Intent Inference"),
        
        # Stage 5: Generic Answer
        ("bagaimana cara presentasi yang baik", "Stage 5 - Generic Answer"),
        
        # Stage 6: Fallback
        ("xyz abc qwerty", "Stage 6 - Fallback"),
    ]
    
    print("\n" + "="*60)
    print("🚀 CHATBOT NLP PROCESSING TEST")
    print("="*60)
    print("Monitor Terminal untuk melihat NLP Processing Stages!\n")
    
    for message, stage_name in test_messages:
        print(f"\n⭐ Testing: {stage_name}")
        send_message(message)

def monitor_processing():
    """Monitor mode - kirim pesan dan lihat processing"""
    
    print("\n" + "="*60)
    print("📊 CHATBOT NLP MONITOR")
    print("="*60)
    print("Lihat terminal server untuk NLP processing logs")
    print("Ketik 'quit' untuk keluar\n")
    
    while True:
        user_input = input("Ketik pesan (atau 'quit'): ").strip()
        
        if user_input.lower() == 'quit':
            print("👋 Bye!")
            break
        
        if user_input:
            send_message(user_input)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            # Mode test otomatis
            test_nlp_stages()
        elif sys.argv[1] == "monitor":
            # Mode monitor interaktif
            monitor_processing()
    else:
        # Default: tampilkan menu
        print("\n" + "="*60)
        print("🤖 NLP MONITOR TOOL")
        print("="*60)
        print("\nUsage:")
        print("  python monitor.py test      - Run automated tests")
        print("  python monitor.py monitor   - Interactive monitoring")
        print("\nOr copy-paste functions di Python REPL untuk testing manual")

