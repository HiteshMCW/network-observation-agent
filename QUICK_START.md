# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Setup Environment

```bash
cd networkingAgent
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit `.env` file:
```ini
# Get these from your accounts
GEMINI_API_KEY=your_gemini_api_key_here
MERAKI_API_KEY=your_meraki_api_key_here

# Your network details
NETWORK_ID=L_123456789
ORGANIZATION_ID=123456
SERIAL=Q2XX-XXXX-XXXX

# Use mock server for testing
USE_MOCK=true
```

### 3. Start Mock Server (for testing)

```bash
# Terminal 1
python server/mock_server.py
```

### 4. Run the Agent

```bash
# Terminal 2
python main.py --test
```

### 5. Try Interactive Mode

```bash
python main.py
# Type 'monitor' and press Enter
```

## 🎯 Basic Commands

### Test Connection
```bash
python main.py --test
```

### Interactive Chat
```bash
python main.py
# Try: monitor, analyze, security, fix, tools, help
```

### Automated Analysis
```bash
# Run all phases
python main.py --automate

# Run specific phase
python main.py --automate --phase=1
```

### Uplink Management
```bash
# Policy-based routing
python main.py --uplink

# Latency-based routing  
python main.py --uplink-through-latency
```

## 🔧 Getting API Keys

### Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create new API key
3. Copy to `.env` file

### Meraki API Key
1. Log in to [Meraki Dashboard](https://dashboard.meraki.com)
2. Go to Organization > Settings > Dashboard API access
3. Generate API key
4. Copy to `.env` file

## 📊 Sample Output

```
🚀 Starting Network Orchestration Agent...
📋 AI-powered network management for Cisco Meraki
============================================================
✅ Configuration loaded:
   - Use Mock: true
   - Base URL: http://127.0.0.1:8000
   - Network ID: L_123456789
   - LLM Model: gemini-2.5-flash
✅ MCP Server connected with 25 tools available
✅ LLM connected: OK
✅ All connections successful!
```

## 🆘 Troubleshooting

### Import Errors
```bash
pip install -r requirements.txt --upgrade
```

### API Key Issues
- Verify keys are correct in `.env`
- Check Gemini API key has quota
- Ensure Meraki API key has permissions

### Connection Issues
- Start mock server: `python server/mock_server.py`
- Check `USE_MOCK=true` in `.env`
- Verify network IDs are correct

## 📚 Next Steps

1. Read the full [README.md](README.md)
2. Try different execution modes
3. Customize policies in `policy.txt`
4. Test with real Meraki API (set `USE_MOCK=false`)

## 🎉 Success!

You're now ready to use the Network Orchestration Agent! 🎊