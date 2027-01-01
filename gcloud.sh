#!/bin/bash

# single set up, doesnt add secrets or iam role (secret read per secret + run job)

gcloud builds submit --tag gcr.io/${PROJECT_ID}/lvt-scheduled .

gcloud run jobs create lvt-scheduled \
  --image=gcr.io/${PROJECT_ID}/lvt-scheduled \
  --region=europe-west2 \
  --max-retries=1 \
  --task-timeout=60s

gcloud run jobs update lvt-scheduled   --region=europe-west2   --update-secrets="R2_ACCESS_KEY_ID=r2-access-key-id:latest,R2_SECRET_ACCESS_KEY=r2-access-key-secret:latest,R2_ENDPOINT_URL=r2-endpoint-url:latest"