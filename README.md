# Gender Predictor API

AI-powered gender prediction API supporting both Arabic and English names with high accuracy and confidence scoring.

## Features

- 🌍 **Multilingual Support**: Arabic and English name detection
- 🎯 **High Accuracy**: Uses fuzzy matching with confidence scoring
- ⚡ **Fast Performance**: In-memory datasets with optional Redis caching
- 📊 **Batch Processing**: Handle multiple names in a single request
- 🔧 **Configurable**: Adjustable confidence thresholds
- 🐳 **Docker Ready**: Easy deployment with Docker

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd GenderPredictor

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Mac/Linux
# venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
```

### Prepare Datasets

Place your datasets in the `datasets/` directory:

- `arabic_names.csv`
- `english_names.csv`

Expected CSV format:

```csv
name,gender,frequency
محمد,male,18342
فاطمة,female,17221
```

### Run the API

```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## API Endpoints

### 1. Predict Single Name

```bash
GET /api/v1/predict-gender?name=محمد
```

Response:

```json
{
  "input": "محمد",
  "gender": "male",
  "confidence": 99.1,
  "language": "ar",
  "matched_name": "محمد"
}
```

### 2. Predict Batch

```bash
POST /api/v1/predict-gender/batch
Content-Type: application/json

{
  "names": ["محمد", "Sara", "Fatima"],
  "threshold": 70
}
```

Response:

```json
{
  "results": [
    {
      "input": "محمد",
      "gender": "male",
      "confidence": 99.1,
      "language": "ar"
    },
    {
      "input": "Sara",
      "gender": "female",
      "confidence": 95.6,
      "language": "en"
    }
  ]
}
```

### 3. Health Check

```bash
GET /health
```

## Configuration

Edit `.env` file to configure:

- `DEFAULT_CONFIDENCE_THRESHOLD`: Minimum confidence score (default: 70.0)
- `MAX_BATCH_SIZE`: Maximum names per batch request (default: 100)
- `REDIS_ENABLED`: Enable Redis caching (default: false)

## Docker Deployment

```bash
# Build image
docker build -t gender-predictor .

# Run container
docker run -d -p 8000:8000 --name gender-predictor gender-predictor
```

## Testing

```bash
pytest tests/
```

## Tech Stack

- **Framework**: FastAPI
- **Language Detection**: langdetect, fasttext
- **Similarity Matching**: rapidfuzz
- **Data Processing**: pandas, numpy
- **Text Normalization**: camel-tools, unidecode
- **Caching**: Redis (optional)
- **Database**: PostgreSQL (optional)

## License

MIT License
