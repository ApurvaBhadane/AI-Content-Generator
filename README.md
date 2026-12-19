# AI Content Generator

A Streamlit web app that generates **blog posts, social media captions and text summaries** from a topic and a tone, using the OpenRouter API.

## 🚀 Live Demo

[Click here to try AI Content Generator](https://ai-content-generator-m3unsnxjuqo4wfrdsf8dok.streamlit.app/)

## Features
- 3 content types: Blog post, Social media caption (3 options), Text summary
- 6 tones: Professional, Friendly, Funny, Inspirational, Persuasive, Informative
- Length control for blog posts and summaries
- **Regenerate** for a new version with the same settings
- **Refine** to change the result (for example "make it shorter")
- Word count, character count and characters without spaces
- Copy-to-clipboard (copy icon in the "Copy text" tab) and .txt download
- Error handling for: empty topic, missing or invalid API key, no credits, rate limit, server errors, timeout, no internet, empty or unexpected answers

## Tech stack
- Python 3.x
- Streamlit (web interface)
- OpenRouter API (OpenAI-compatible chat API), model `openrouter/free`, which automatically selects an available free model
- `requests` for the API call

## Project structure
```
streamlit_app.py   user interface and styling
generator.py       API call, input validation, error handling, text counts
prompts.py         system prompt and prompt templates
tests/             automated tests (no API key needed)
sample_outputs/    sample generated content
.streamlit/        theme (config.toml) and your private key file (secrets.toml, not uploaded)
requirements.txt   packages
```

## Setup
1. Install Python 3.x from https://www.python.org (tick "Add Python to PATH").
2. Open a terminal in the project folder and run:
```bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## API key setup
The app reads the key from a private file, so it is never typed into the app or written in the code.
1. Create a free account at https://openrouter.ai and open https://openrouter.ai/keys.
2. Click **Create key** and copy it (it starts with `sk-or-`). It is shown only once.
3. In the project, create a file `.streamlit/secrets.toml` with this one line:
```toml
OPENROUTER_API_KEY = "sk-or-your-key-here"
```
4. Never upload this file. It is listed in `.gitignore`.

On Streamlit Community Cloud, paste the same line in **App settings > Secrets** instead.

## Run
```bash
streamlit run streamlit_app.py
```
The app opens at http://localhost:8501. The sidebar shows "Key found" when the key is detected.

## Run the tests
```bash
python tests/test_generator.py
```
The 21 tests use a fake API response, so they need no key and no internet.

## Prompt templates
All templates are in `prompts.py`.
- **System prompt:** sets the role (professional content writer) and rules: output only the content, no introductions like "Sure, here is...", never invent statistics or quotes.
- **Blog post:** title, short introduction, 3 sections with headings, and a conclusion, in Markdown, with a target word count.
- **Social media caption:** 3 numbered captions of at most 40 words, each with a hook, 1-3 emojis and 3-5 hashtags.
- **Text summary:** a one-sentence overview, 3-5 bullet points, and a word limit.
- **Tone:** each tone is described in words (for example Funny = "light-hearted and witty, with gentle humour"), which guides the model better than the tone name alone.
- **Refine prompt:** sends the earlier output plus the user's instruction and asks to keep the same format.

## Error handling
| Situation | What the user sees |
|---|---|
| Empty topic | "Please enter a topic first." |
| Missing key | Message explaining where to add the key |
| Wrong key (401) | "Invalid API key" |
| No credits (402) | Message to use the free model |
| Rate limit (429) | "Wait a minute and try again" |
| Server error (5xx) | "The AI service is having problems" |
| Timeout or no internet | A clear retry message |
| Empty or unexpected answer | A message to click Regenerate |

## Sample outputs
See the `sample_outputs/` folder for three examples:
1. Blog post: "Benefits of learning Python"
2. Social media caption: "Launching an eco-friendly water bottle"
3. Text summary: "How machine learning recommends movies"

## Security
- The API key is stored only in `.streamlit/secrets.toml` (or Streamlit Cloud Secrets) and is never written in the code.
- `.gitignore` keeps the key file and the `venv` folder out of the repository.
- If a key is ever exposed, delete it at https://openrouter.ai/keys and create a new one.

## Why OpenRouter
One key and one request format give access to many models, including free ones, and the format matches OpenAI's chat API. The model name is set in one place (`DEFAULT_MODEL` in `generator.py`).

## Limitations
- Free models can be slow, rate limited, and vary in quality between requests.
- Generated text should be checked for facts before publishing.