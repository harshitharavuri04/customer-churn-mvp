#!/bin/bash
echo 'Starting Customer Churn Prediction API Deployment...'
docker-compose build
docker-compose up -d
echo 'API available at: http://localhost:5000'
echo 'Use: docker-compose logs -f to view logs'
echo 'Use: docker-compose down to stop'
