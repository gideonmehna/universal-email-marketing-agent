# Universal Email Marketing Agent

A modular, self-monitoring email marketing agent that works with OR without API access.

## 🎯 Core Philosophy

The agent adapts to available resources:

- ✅ **Full API mode**: Completely automated (Gemini/Claude generates emails)
- ✅ **Hybrid mode**: AI generates templates, human approves/edits
- ✅ **Manual mode**: Human writes templates, AI personalizes variables
- ✅ **Graceful degradation**: Works even if API fails mid-campaign

### Key Innovation: Human-in-the-Loop by Design

The agent is designed to work seamlessly with or without AI, gracefully falling back to human input when needed.

## 📁 Project Structure

```
universal-email-marketing-agent/
├── config/              # Configuration files
├── core/                # Core orchestrator and managers
├── email_generation/    # Email generation modules
├── email_sending/       # Email sending providers
├── data_management/    # Contact loading and processing
├── tracking/           # Email tracking
├── monitoring/         # Health and metrics
├── workflows/          # Drip campaigns, follow-ups
├── human_interface/    # CLI and web interfaces
├── outputs/            # Reports and exports
├── templates/          # Email templates
├── credentials/        # API keys and OAuth
├── logs/               # Campaign logs
├── data/               # Contact data and analytics
└── main.py            # Entry point
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
cd universal-email-marketing-agent

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
export GEMINI_API_KEY="your-key-here"  # Optional
export SMTP_USER="your-smtp-user"      # If using SMTP
export SMTP_PASS="your-smtp-pass"      # If using SMTP
```

### 2. Configure Campaign

Copy and edit a campaign config:

```bash
cp config/campaigns/template_campaign.yaml config/campaigns/my_campaign.yaml
# Edit my_campaign.yaml with your settings
```

### 3. Run Campaign

```bash
# Run in hybrid mode (AI generates, human approves)
python main.py config/campaigns/my_campaign.yaml --mode hybrid

# Run in full auto mode (AI generates everything)
python main.py config/campaigns/my_campaign.yaml --mode full_auto

# Run in manual mode (use templates)
python main.py config/campaigns/my_campaign.yaml --mode manual_templates
```

## 📋 Operating Modes

### Full Auto Mode

AI generates all emails automatically:

```bash
python main.py config/campaigns/my_campaign.yaml --mode full_auto
```

**What happens:**
- ✅ AI generates all emails
- ✅ Sends automatically (within rate limits)
- ✅ No human input needed
- ✅ Monitors and self-corrects

### Hybrid Mode

AI generates, human approves:

```bash
python main.py config/campaigns/my_campaign.yaml --mode hybrid
```

**What happens:**
- ✅ AI generates batch of 10 emails
- 🙋 Shows them to you for approval
- ✅ You approve/edit/reject
- ✅ Sends approved emails
- 🔄 Repeats

### Manual Templates Mode

Use pre-written templates:

```bash
python main.py config/campaigns/my_campaign.yaml --mode manual_templates
```

**What happens:**
- ✅ Uses templates from `templates/drafts/`
- ✅ Fills in variables (`{church_name}`, etc.)
- 🙋 Shows preview
- ✅ Sends after approval

## ⚙️ Configuration

### Campaign Configuration

Edit `config/campaigns/your_campaign.yaml`:

```yaml
campaign:
  name: "My Campaign"
  description: "Campaign description"
  start_date: "2026-01-01"
  end_date: "2026-12-31"

mode:
  type: "hybrid"  # or "full_auto", "manual_templates"
  
contacts:
  source: "csv"  # or "google_sheets", "json"
  csv_path: "data/contacts/contacts.csv"

sending:
  provider: "smtp"  # or "gmail", "sendgrid"
  rate_limits:
    emails_per_day: 50
    emails_per_hour: 10
```

### Email Providers

#### Gmail

1. Set up OAuth credentials (see Google Cloud Console)
2. Place credentials in `credentials/gmail_oauth.json`
3. Set `provider: "gmail"` in config

#### SMTP

1. Set environment variables:
   ```bash
   export SMTP_USER="your-username"
   export SMTP_PASS="your-password"
   ```
2. Configure in campaign YAML:
   ```yaml
   sending:
     provider: "smtp"
     smtp:
       host: "smtp.example.com"
       port: 587
   ```

#### SendGrid

1. Set API key:
   ```bash
   export SENDGRID_API_KEY="your-key"
   ```
2. Set `provider: "sendgrid"` in config

## 📊 Features

### Human-in-the-Loop

The agent gracefully handles AI unavailability:

- **AI fails?** → Falls back to templates
- **Templates fail?** → Asks human for input
- **No interruption** → Campaign continues seamlessly

### Rate Limiting

Respects email provider limits:

- Daily sending limits
- Hourly sending limits
- Delay between emails
- Gradual warmup schedule

### Monitoring

Tracks campaign health:

- Email delivery rates
- Open rates
- Click rates
- Bounce rates
- Error tracking

### State Management

Campaigns can be paused and resumed:

- State persisted to disk
- Resume from where you left off
- No data loss on crashes

## 🔧 Development

### Project Structure

- `core/` - Main orchestrator and state management
- `email_generation/` - AI and template-based generation
- `email_sending/` - Gmail, SMTP, SendGrid senders
- `data_management/` - Contact loading and validation
- `monitoring/` - Health monitoring and metrics
- `human_interface/` - CLI and web interfaces

### Adding New Features

1. Create module in appropriate directory
2. Add to `__init__.py`
3. Integrate in `core/agent.py`
4. Update configuration schema

## 📝 Examples

### Example 1: Simple Campaign

```yaml
campaign:
  name: "Welcome Campaign"
  
mode:
  type: "manual_templates"
  
contacts:
  source: "csv"
  csv_path: "data/contacts.csv"
  
sending:
  provider: "smtp"
  test_mode:
    enabled: true
    send_to: "test@example.com"
```

### Example 2: AI-Powered Campaign

```yaml
campaign:
  name: "AI Campaign"
  
mode:
  type: "hybrid"
  
email_generation:
  ai:
    provider: "gemini"
    prompts:
      base_prompt: "Write a friendly email to {name}..."
  
sending:
  provider: "gmail"
  rate_limits:
    emails_per_day: 100
```

## 🛡️ Safety & Compliance

- Unsubscribe handling
- Spam prevention
- Legal compliance (physical address, company name)
- Rate limiting
- Test mode for safe testing

## 📈 Monitoring

Check campaign progress:

- `logs/campaigns/` - Campaign logs
- `logs/emails_sent/` - Individual email logs
- `data/analytics/` - Campaign analytics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

Built with:
- Python 3.11+
- Google Gemini / Anthropic Claude / OpenAI
- Gmail API / SMTP / SendGrid
- BeautifulSoup4, Pandas, Flask

---

**Need help?** Check the logs in `logs/` directory or open an issue.

