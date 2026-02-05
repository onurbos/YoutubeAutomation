# YouTube Automation Project

An automated system for creating and uploading YouTube Shorts videos using AI technologies. This project leverages Google's Gemini AI for script generation, Stable Diffusion models for image and video creation, and integrates with YouTube's API for seamless uploading.

## Features

- **Automated Content Creation**: Generates complete YouTube Shorts from trending topics
- **AI-Powered Scripts**: Uses Google Gemini to create engaging video scripts in Turkish
- **Visual Generation**: Creates images using SDXL Turbo and converts them to videos with Stable Video Diffusion
- **Text-to-Speech**: Adds voice narration using Google Text-to-Speech (gTTS)
- **Video Editing**: Combines all elements into a final video using MoviePy
- **Trend Monitoring**: Automatically detects trending topics on YouTube
- **Scheduled Posting**: Runs on a schedule to post content at optimal times
- **YouTube Integration**: Authenticates and uploads videos directly to YouTube

## Project Structure

```
YouTubeAutomation/
├── ai_engine.py          # Main AI engine for content generation
├── config.py             # Configuration file with API keys and settings
├── youtube_manager.py    # YouTube API integration and uploading
├── main_scheduler.py     # Scheduled job runner
├── run_now.py            # Manual execution script
├── dynamic_studio.py     # Additional studio features
├── client_secret.json    # Google API credentials (not included)
├── ai_models_cache/      # Cached AI models
│   ├── models--stabilityai--sdxl-turbo/
│   └── models--stabilityai--stable-video-diffusion-img2vid-xt/
├── output_videos/        # Generated video outputs
└── __pycache__/          # Python cache files
```

## Prerequisites

- Python 3.8 or higher
- NVIDIA GPU with at least 4GB VRAM (recommended for faster processing)
- Google Cloud Project with YouTube Data API enabled
- Google AI Studio account for Gemini API key

## Installation

1. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd YouTubeAutomation
   ```

2. **Install dependencies**:
   ```bash
   pip install torch diffusers google-generativeai gtts moviepy google-auth-oauthlib google-auth google-api-python-client schedule
   ```

3. **Set up Google API credentials**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable YouTube Data API v3
   - Create OAuth 2.0 credentials
   - Download the `client_secret.json` file and place it in the project root

4. **Configure API keys**:
   - Edit `config.py`
   - Add your Google Gemini API key to `GEMINI_API_KEY`
   - Ensure `CLIENT_SECRETS_FILE` points to your `client_secret.json`

## Usage

### Manual Execution

Run the system immediately for testing:

```bash
python run_now.py
```

This will:
1. Check for trending topics on YouTube (Turkey region)
2. Generate a script using Gemini AI
3. Create visual content with AI models
4. Produce a video with voice narration
5. Upload to YouTube

### Scheduled Execution

For automated posting:

```bash
python main_scheduler.py
```

The system will run twice daily at 11:00 and 19:00 by default. Modify the schedule in `main_scheduler.py` as needed.

## Configuration

Key settings in `config.py`:

- `GEMINI_API_KEY`: Your Google Gemini API key
- `OUTPUT_DIR`: Directory for generated videos (default: "output_videos")
- `VIDEO_FPS`: Video frame rate (default: 24)
- `VIDEO_WIDTH/HEIGHT`: Video dimensions (default: 1080x1920 for Shorts)
- `CLIENT_SECRETS_FILE`: Path to Google API credentials

## AI Models

The system uses pre-trained models cached locally:

- **SDXL Turbo**: For high-quality image generation from text prompts
- **Stable Video Diffusion**: For converting images to short video clips

Models are automatically downloaded on first run and cached in `ai_models_cache/`.

## Requirements

### Hardware
- **Minimum**: CPU-only processing (slower)
- **Recommended**: NVIDIA GPU with 4GB+ VRAM for optimal performance

### Software
- Python 3.8+
- FFmpeg (for video processing)
- CUDA (if using GPU acceleration)

## Troubleshooting

### Common Issues

1. **Authentication Errors**:
   - Ensure `client_secret.json` is correctly placed
   - Run the script once to complete OAuth flow

2. **Memory Issues**:
   - The system is optimized for 4GB VRAM GPUs
   - Reduce `num_inference_steps` in `ai_engine.py` if needed

3. **API Quotas**:
   - Check Google Cloud API quotas
   - Gemini API has rate limits

4. **Model Download Issues**:
   - Ensure stable internet connection for initial model downloads
   - Models are cached locally after first download

## Security Notes

- API keys are stored in plain text in `config.py` - consider using environment variables for production
- `client_secret.json` contains sensitive credentials - keep secure
- Generated `token.pickle` contains authentication tokens

## License

This project is for educational purposes. Please comply with YouTube's terms of service and API usage policies.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Disclaimer

This tool automates content creation but does not guarantee engagement or compliance with platform policies. Use responsibly and monitor your content.