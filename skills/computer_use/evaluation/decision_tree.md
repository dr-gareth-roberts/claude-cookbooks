# Decision Tree: Is Computer Use Right for Your Task?

Use this guide to determine if Computer Use is the best approach for your automation needs.

## Quick Decision Flowchart

```
START: "I want to automate [task]"
  │
  ▼
┌─────────────────────────────────────┐
│ Does a good API exist for this task?│
└─────────────────────────────────────┘
  │
  ├── YES, and it's reliable ──────────► Use the API
  │                                       (faster, more reliable)
  │
  ├── YES, but it has problems ────────► See "Bad API" section below
  │
  └── NO API exists ───────────────────► Computer Use is likely
                                          your best option ✓
```

## The Five Questions

### 1. Does an API exist?

| Situation | Recommendation |
|-----------|---------------|
| Good, documented API | Use the API - Computer Use is overkill |
| API exists but is terrible | Consider Computer Use (see details below) |
| API requires expensive licensing | Computer Use may be cost-effective |
| No API at all | Computer Use is your best option ✓ |

### 2. What makes the API "bad"?

If an API exists but has issues, evaluate:

| Problem | Computer Use? | Notes |
|---------|--------------|-------|
| Rate limited | ✓ Maybe | CU can be slower but unlimited |
| Poor documentation | ✓ Maybe | UI is often self-documenting |
| Missing features | ✓ Yes | UI often has more features |
| Requires auth you don't have | ✓ Yes | Use existing UI credentials |
| Returns incomplete data | ✓ Yes | UI often shows more |
| Frequently changes | ⚠️ Careful | UI changes too, but differently |
| Unreliable/buggy | ⚠️ Careful | CU adds another failure mode |

### 3. Is visual understanding required?

| Task Type | Recommendation |
|-----------|---------------|
| Read charts, graphs, visualizations | ✓ Computer Use excels |
| Verify visual layout/design | ✓ Computer Use excels |
| Check UI for errors/anomalies | ✓ Computer Use excels |
| Pure data processing | API preferred if available |
| Text extraction only | Consider OCR tools first |

### 4. How often does this task run?

| Frequency | Recommendation |
|-----------|---------------|
| One-time task | ✓ Computer Use (fast setup) |
| Daily or weekly | ✓ Computer Use (worth investment) |
| Hourly | ✓ Computer Use (monitor reliability) |
| Every few minutes | ⚠️ Consider if latency acceptable |
| Per-second scale | ✗ Need proper API integration |

### 5. Is there a human doing this today?

| Current State | Recommendation |
|---------------|---------------|
| Human does it manually | ✓ Perfect for Computer Use |
| Semi-automated with manual steps | ✓ CU can fill gaps |
| No one does this today | Think carefully if needed |

## Confidence Score Calculator

Count your ✓ marks from the questions above:

| Score | Recommendation |
|-------|---------------|
| 4-5 ✓ | **Excellent fit** - Proceed with Computer Use |
| 2-3 ✓ | **Good fit** - Computer Use will likely work well |
| 1 ✓ | **Marginal** - Evaluate alternatives first |
| 0 ✓ | **Not recommended** - Use API or other approach |

## Common Scenarios

### Clearly Good Fits ✓

| Scenario | Why Computer Use Works |
|----------|----------------------|
| Legacy enterprise system (no API) | Only way to automate |
| Copying data between unconnected systems | Bridges the gap |
| Generating reports from dashboards | Visual + interactive |
| Filling forms in vendor portals | Uses existing UI access |
| Visual QA testing | Understands visual layout |
| Automating desktop applications | APIs rarely exist |

### Clearly Bad Fits ✗

| Scenario | Better Alternative |
|----------|-------------------|
| Processing API data | Use the API directly |
| High-frequency trading | Need microsecond latency |
| Simple file operations | Use standard libraries |
| Database operations | Use database drivers |
| Well-documented SaaS (Stripe, Twilio) | Use official SDKs |

### It Depends ⚠️

| Scenario | Consider |
|----------|----------|
| Web scraping | Try Playwright/Selenium first, CU for anti-bot sites |
| Form submission | API first, CU if no API or complex validation |
| File downloads | Direct URLs if available, CU if login required |
| Data entry | CU if legacy system, API if modern |

## Anti-Patterns to Avoid

**Don't use Computer Use for:**

1. **Tasks with good APIs** - Unnecessary complexity
2. **Security-critical operations** - Reduced auditability
3. **Sub-second response requirements** - Too slow
4. **Highly variable UIs** - Maintenance nightmare
5. **Simple text operations** - Overkill
6. **When you own the target system** - Build a proper API

## ROI Quick Calculator

```
Manual effort:
  Time per task:        ____ minutes
  Frequency:            ____ per month
  Monthly manual time:  ____ hours

Automation effort:
  Development time:     ____ hours (typically 4-16)
  Monthly maintenance:  ____ hours (typically 1-2)

Savings:
  Monthly time saved:   ____ hours
  Break-even point:     ____ months
```

**Rule of thumb:** If break-even < 3 months and task is stable, automate it.

## Decision Examples

### Example 1: Monday Reports

> "Every Monday I spend 2 hours extracting data from 5 dashboards and compiling a report."

- ✓ No unified API across dashboards
- ✓ Visual data (charts, tables)
- ✓ Weekly frequency
- ✓ Currently manual
- ✓ Clear UI patterns

**Verdict: Excellent fit for Computer Use**

### Example 2: Order Processing

> "We receive orders via Shopify API and need to enter them in our old inventory system."

- ✓ Legacy system has no API
- ✓ Currently manual data entry
- ✓ Daily task
- ✓ Stable UI

**Verdict: Perfect bridge use case**

### Example 3: Payment Processing

> "Process 10,000 payments per hour through our payment gateway."

- ✗ Payment gateway has API
- ✗ High frequency requirement
- ✗ Security-critical

**Verdict: Use the API - Computer Use is wrong tool**

### Example 4: Visual QA

> "Check that our web app looks correct on different browsers."

- ✓ Visual verification needed
- ✓ No API for visual comparison
- ✓ AI understands layout, not just pixels

**Verdict: Good fit - CU adds understanding over pixel-matching**

## Next Steps

If Computer Use is right for your task:

1. **Start small** - Automate the simplest version first
2. **Add verification** - Always verify actions succeeded
3. **Handle errors** - Build in retry and recovery
4. **Monitor** - Track success rates over time
5. **Iterate** - Improve based on failure patterns

→ Continue to the [main guide](../guide.ipynb) for implementation
