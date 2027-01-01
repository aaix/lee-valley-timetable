#!/bin/bash

# only run once to create scheduled

gcloud scheduler jobs create http lvt-scheduled-hourly \
  --location=europe-west2 \
  --schedule="0 * * * *" \
  --uri="https://run.googleapis.com/v2/projects/${PROJECT_ID}/locations/europe-west2/jobs/lvt-scheduled:run" \
  --http-method=POST \
  --oauth-service-account-email=lvt-scheduled-sa@${PROJECT_ID}.iam.gserviceaccount.com
