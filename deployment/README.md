# Customer Churn Prediction API - Deployment

## Quick Start

1. Prerequisites: Docker and Docker Compose
2. Deploy: ./deploy.sh
3. Test: curl http://localhost:5000/health

## Commands

- Start: docker-compose up -d
- Stop: docker-compose down
- Logs: docker-compose logs -f
- Status: docker-compose ps

## API Endpoints

- GET / - API information
- GET /health - Health check
- POST /predict - Single prediction
- POST /predict_batch - Batch predictions
- GET /stats - Statistics
