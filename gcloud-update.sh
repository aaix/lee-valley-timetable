#!/bin/bash

# run to rebuild and retarget job at new image, doesnt need rescheduling

gcloud builds submit --tag gcr.io/${PROJECT_ID}/lvt-scheduled:latest .

gcloud run jobs update lvt-scheduled \
  --region=europe-west2 \
  --project=${PROJECT_ID} \
  --image=gcr.io/${PROJECT_ID}/lvt-scheduled:latest