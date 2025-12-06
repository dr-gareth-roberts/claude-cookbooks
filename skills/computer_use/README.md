# Computer Use: Automate What APIs Can't

> "I spend 2 hours every Monday copying data between systems that don't talk to each other."

Sound familiar? **Computer Use** lets Claude interact with any application through its visual interface—just like a human would. No API required.

## Is This Cookbook For You?

**Yes, if you:**

- Have manual tasks involving clicking through UIs
- Work with legacy systems that have no API
- Need to bridge systems that don't integrate
- Want to automate "the last manual step" in a workflow
- Need visual verification ("does this look right?")

**Probably not, if you:**

- Have a good API available (use that instead—it's faster and more reliable)
- Need to process thousands of requests per second
- The task doesn't involve a visual interface

## What You'll Learn

| Part | Topic | Time |
|------|-------|------|
| 1 | When Computer Use is the right tool (and when it isn't) | 10 min |
| 2 | Your first automation—click, type, verify | 20 min |
| 3 | Real-world patterns for common scenarios | 30 min |
| 4 | Making it robust—error handling and recovery | 20 min |

## Quick Start

```python
from anthropic import Anthropic
from patterns import ComputerUseClient

# Initialize client
client = ComputerUseClient()

# Describe what you want to do in natural language
result = client.execute_workflow([
    {"action": "navigate", "target": "the Settings menu"},
    {"action": "click", "target": "Export Data button"},
    {"action": "wait_for", "condition": "download complete message"},
    {"action": "extract", "what": "the confirmation number"}
])

print(f"Export complete: {result.data['confirmation_number']}")
```

## Contents

- [`guide.ipynb`](guide.ipynb) - Main tutorial (start here)
- [`patterns/`](patterns/) - Reusable Python modules for common operations
- [`examples/`](examples/) - Standalone runnable examples
- [`evaluation/`](evaluation/) - Decision framework and metrics

## Prerequisites

- Python 3.11+
- Anthropic API key with Computer Use access
- A desktop environment (local or cloud VM)

## Setup

```bash
# 1. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

Get your API key from: https://console.anthropic.com/

## The Five Signs You Need Computer Use

1. **"There's no API"** - Legacy systems, internal tools, vendor portals
2. **"The API is terrible"** - Rate limited, poorly documented, missing features
3. **"It's the last manual step"** - 95% automated, 5% copy-paste
4. **"I need to see it"** - Visual verification, chart reading, layout checks
5. **"These systems don't talk"** - Bridging incompatible applications

## Real-World Examples

| Scenario | Before | After |
|----------|--------|-------|
| Monday reports | 2 hours clicking through dashboards | 5 minutes automated |
| Order entry | Manual copy from Shopify to legacy system | Fully automated bridge |
| Vendor checks | Click through 50 product pages daily | Automated extraction |
| Config audits | Manual screenshot comparison | Automated verification |

## Resources

- [Computer Use Documentation](https://docs.anthropic.com/en/docs/agents-and-tools/computer-use)
- [API Reference](https://docs.anthropic.com/en/api/messages)
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook)

## Feedback

Computer Use is evolving rapidly. Share your feedback to help us improve!
