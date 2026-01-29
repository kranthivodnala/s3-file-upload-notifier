# S3 Upload Notification System (Lambda + SNS)

This project implements an **event-driven notification system** where any file uploaded to an Amazon S3 bucket automatically triggers an AWS Lambda function, which generates a **pre-signed URL** and sends it via **Amazon SNS (Email)**.

---

## 🧩 Architecture Overview

This project follows a simple **event-driven flow**:

1. A file is uploaded to an S3 bucket
2. S3 emits an `ObjectCreated` event
3. Lambda is automatically triggered
4. Lambda generates a pre-signed URL for the uploaded file
5. Lambda publishes the URL to an SNS topic
6. SNS delivers the email to subscribed recipients

```
S3 (Object Upload)
      ↓
S3 Event Notification
      ↓
AWS Lambda
      ↓
Generate Pre-Signed URL
      ↓
Amazon SNS
      ↓
Email Notification
```

---

## 📂 Repository Folder Structure

```
s3-file-upload-notifier/
├── lambda/
│   ├── handler.py              # Lambda function code
│   └── requirements.txt        # (optional) Python dependencies
│
├── iam/
│   └── lambda-policy.json      # IAM policy for Lambda execution role
│
├── .gitignore
└── README.md                   # Project documentation
```

---

## 🚀 Features

* Event-driven (no polling or scheduling)
* One email per uploaded file
* Secure access using S3 pre-signed URLs
* No AWS access required for recipients
* Minimal IAM permissions (least privilege)
* Scales automatically

---

## 🛠️ Prerequisites

* AWS Account
* S3 Bucket (example: `daily-report-notify`)
* AWS Lambda (Python 3.9+)
* Amazon SNS Topic
* Verified email subscription in SNS

---

## 🪜 Step-by-Step Implementation Guide

Follow these steps **in order**.

---

### Step 1: Create the S3 Bucket

1. Go to **S3 → Create bucket**
2. Bucket name: `daily-report-notify`
3. Keep default settings (block public access ON)
4. Create bucket

This bucket will store the files you want to notify users about.

---

### Step 2: Create an SNS Topic (Email Notifications)

1. Go to **SNS → Topics → Create topic**
2. Type: `Standard`
3. Name: `s3-file-upload-topic`
4. Create topic

#### Add Email Subscription

1. Open the topic → **Create subscription**
2. Protocol: `Email`
3. Endpoint: `your-email@example.com`
4. Create subscription
5. Check your email and **confirm the subscription**

⚠️ Emails will not be delivered until subscription is confirmed.

---

### Step 3: Create IAM Role for Lambda

1. Go to **IAM → Roles → Create role**
2. Trusted entity: `Lambda`
3. Attach permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::<bucket-name>/*"
    },
    {
      "Effect": "Allow",
      "Action": "sns:Publish",
      "Resource": "*"
    }
  ]
}
```

4. Name role: `lambda-s3-sns-role`

---

### Step 4: Create the Lambda Function

1. Go to **Lambda → Create function**
2. Author from scratch
3. Name: `s3-upload-notifier`
4. Runtime: Python 3.9+
5. Execution role: Use existing role → `lambda-s3-sns-role`

#### Add Environment Variables

```
SNS_TOPIC_ARN = <your-sns-topic-arn>
URL_EXPIRY    = 86400
```

#### Add Lambda Code

Copy the contents of `lambda/handler.py` into the Lambda editor and deploy.

---

### Step 5: Enable S3 → Lambda Trigger

1. Go to **S3 → daily-report-notify → Properties**
2. Scroll to **Event notifications → Create event notification**
3. Name: `html-upload-trigger`
4. Event types: `ObjectCreated (All)`
5. Suffix filter: `.html` (optional)
6. Destination: Lambda function → `s3-upload-notifier`
7. Save

AWS automatically adds invoke permissions to Lambda.

---

### Step 6: Test the End-to-End Flow

❌ Do NOT use Lambda test events

✅ Upload a file to S3:

```
aws s3 cp report.html s3://daily-report-notify/
```

Expected behavior:

* Lambda triggers automatically
* Pre-signed URL is generated
* SNS sends email with the link

---

## 📌 Use Cases

* Test automation reports
* Build artifacts distribution
* Secure file sharing without IAM access
* Compliance or audit document delivery

---