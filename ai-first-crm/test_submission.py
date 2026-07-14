#!/usr/bin/env python3
"""Quick test script to verify submission readiness."""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.config.settings import get_settings

settings = get_settings()

print("=== Submission Check List ===\n")

print("1. Settings Verification:")
print(f"   - app_env: {settings.app_env}")
print(f"   - CORS origins list: {settings.cors_origins_list}")
print("✅ Settings loaded correctly")
print()

print("2. Required Files Check:")
required_files = [
    "backend/requirements.txt",
    "backend/.env.example",
    "backend/Dockerfile",
    "frontend/package.json",
    "frontend/.env.example",
    "README.md",
]

all_good = True
for file_path in required_files:
    full_path = Path(__file__).parent / file_path
    if full_path.exists():
        print(f"✅ {file_path}")
    else:
        print(f"❌ {file_path} - MISSING!")
        all_good = False

print()
print("3. LangGraph Tools Check:")
tool_list = [
    "log_interaction",
    "edit_interaction",
    "search_doctor",
    "interaction_history",
    "follow_up_recommendation",
]
from app.langgraph.tools import TOOL_REGISTRY

for tool in tool_list:
    if tool in TOOL_REGISTRY:
        print(f"✅ {tool} tool available")
    else:
        print(f"❌ {tool} tool - MISSING!")
        all_good = False

print()
if all_good:
    print("🚀 Project is READY FOR SUBMISSION!")
else:
    print("⚠️ Some issues need to be fixed!")
