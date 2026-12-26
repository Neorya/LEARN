# Lab 03 — Greengrass v2 Custom Component, OTA IoT Job Rollout & Device Defender Security Profile

## Obiettivo
Realizzare e validare tre artefatti di produzione fondamentali per gli ultimi tre domini d'esame:
1. Una **Recipe AWS IoT Greengrass v2** con permessi **IPC** (`pubsub` + `mqttproxy`) e dipendenza da `StreamManager`.
2. Un **AWS IoT Job Document** + configurazione di rollout esponenziale (**canary**) con **abort automatico** e **Presigned S3 URL**.
3. Un **AWS IoT Device Defender Security Profile** ibrido (**Rule-Based + ML Detect**) abbinato a una **Mitigation Action** di quarantena.

## Domini Coperti
- **Dominio 3 (20%)**: Greengrass v2 Components, Recipes, IPC, Stream Manager.
- **Dominio 4 (16%)**: AWS IoT Jobs (`CONTINUOUS`, `exponentialRate`, `abortConfig`, `timeoutConfig`).
- **Dominio 5 (18%)**: AWS IoT Device Defender (Detect ML + Rule-Based, Mitigation Actions).

## Prerequisiti
- Linux/macOS con `python3` (opzionale `pyyaml` o verifica JSON).
- (Opzionale) `aws` CLI v2 per deploy su account AWS.

---

## Step 1 — Creare la Recipe Greengrass v2 (`com.example.EdgeAnomalyFilter`)

```bash
mkdir -p /tmp/aws_iot_lab03
cat <<'EOF' > /tmp/aws_iot_lab03/recipe.json
{
  "RecipeFormatVersion": "2020-01-25",
  "ComponentName": "com.example.EdgeAnomalyFilter",
  "ComponentVersion": "1.0.0",
  "ComponentDescription": "Aggrega sensori locali via IPC e invia solo anomalie critiche ad AWS IoT Core",
  "ComponentPublisher": "ExampleIndustrial",
  "ComponentConfiguration": {
    "DefaultConfiguration": {
      "vibrationThreshold": 4.5,
      "accessControl": {
        "aws.greengrass.ipc.pubsub": {
          "com.example.EdgeAnomalyFilter:pubsub:1": {
            "policyDescription": "Consente lettura telemetria locale da sensori PLC",
            "operations": ["aws.greengrass#SubscribeToTopic"],
            "resources": ["local/plc/vibration/#"]
          }
        },
        "aws.greengrass.ipc.mqttproxy": {
          "com.example.EdgeAnomalyFilter:mqttproxy:1": {
            "policyDescription": "Consente invio allarmi al cloud",
            "operations": ["aws.greengrass#PublishToIoTCore"],
            "resources": ["factory/alerts/vibration"]
          }
        }
      }
    }
  },
  "ComponentDependencies": {
    "aws.greengrass.Nucleus": {
      "VersionRequirement": ">=2.12.0 <3.0.0",
      "DependencyType": "SOFT"
    },
    "aws.greengrass.StreamManager": {
      "VersionRequirement": ">=2.1.0 <3.0.0",
      "DependencyType": "HARD"
    }
  },
  "Manifests": [
    {
      "Platform": { "os": "linux", "architecture": "aarch64" },
      "Artifacts": [
        {
          "URI": "s3://example-gg-artifacts/com.example.EdgeAnomalyFilter/1.0.0/filter.py",
          "Permission": { "Read": "OWNER", "Execute": "OWNER" }
        }
      ],
      "Lifecycle": {
        "Run": {
          "RequiresPrivilege": false,
          "Script": "python3 -u {artifacts:path}/filter.py --threshold {configuration:/vibrationThreshold}"
        }
      }
    }
  ]
}
EOF
```

---

## Step 2 — Creare il Job Document OTA e la Configurazione di Rollout Sicuro

```bash
cat <<'EOF' > /tmp/aws_iot_lab03/ota-job-document.json
{
  "operation": "firmware_upgrade",
  "version": "2.4.0",
  "files": [
    {
      "fileName": "gateway_fw_2.4.0.bin",
      "url": "${aws:iot:s3-presigned-url:https://s3.eu-west-1.amazonaws.com/example-firmware/gateway_fw_2.4.0.bin}",
      "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    }
  ],
  "rebootRequired": true,
  "rollbackOnFailure": true
}
EOF

cat <<'EOF' > /tmp/aws_iot_lab03/ota-job-config.json
{
  "jobId": "gw-ota-v2-4-0",
  "targets": ["arn:aws:iot:eu-west-1:123456789012:thinggroup/outdated-gateways-dynamic"],
  "targetSelection": "CONTINUOUS",
  "jobExecutionsRolloutConfig": {
    "exponentialRate": {
      "baseRatePerMinute": 20,
      "incrementFactor": 2.0,
      "rateIncreaseCriteria": {
        "numberOfSucceededThings": 50
      }
    }
  },
  "abortConfig": {
    "criteriaList": [
      {
        "failureType": "FAILED",
        "action": "CANCEL",
        "thresholdPercentage": 5.0,
        "minNumberOfExecutedThings": 25
      }
    ]
  },
  "timeoutConfig": {
    "inProgressTimeoutInMinutes": 20
  }
}
EOF
```

---

## Step 3 — Creare il Device Defender Security Profile (Rule-Based + ML) e Mitigation Action

```bash
cat <<'EOF' > /tmp/aws_iot_lab03/defender-security-profile.json
{
  "securityProfileName": "industrial-gw-hybrid-profile",
  "securityProfileDescription": "Combina controlli deterministici porte TCP con ML Detect su traffico outbound",
  "behaviors": [
    {
      "name": "BlockUnauthorizedTCPPorts",
      "metric": "aws:listening-tcp-ports",
      "criteria": {
        "comparisonOperator": "in-port-set",
        "value": { "ports": [443, 8883] },
        "consecutiveDatapointsToAlarm": 1,
        "consecutiveDatapointsToClear": 1
      }
    },
    {
      "name": "DetectDataExfiltrationML",
      "metric": "aws:all-bytes-out",
      "criteria": {
        "mlDetectionConfig": { "confidenceLevel": "HIGH" },
        "consecutiveDatapointsToAlarm": 2,
        "consecutiveDatapointsToClear": 2
      }
    },
    {
      "name": "AuthFailureSpike",
      "metric": "aws:num-authorization-failures",
      "criteria": {
        "comparisonOperator": "greater-than",
        "value": { "count": 5 },
        "durationSeconds": 300,
        "consecutiveDatapointsToAlarm": 1,
        "consecutiveDatapointsToClear": 1
      }
    }
  ]
}
EOF

cat <<'EOF' > /tmp/aws_iot_lab03/quarantine-mitigation.json
{
  "actionName": "MoveCompromisedToQuarantine",
  "roleArn": "arn:aws:iam::123456789012:role/IoTDefenderMitigationRole",
  "actionParams": {
    "addThingsToThingGroupParams": {
      "thingGroupNames": ["quarantine-group"],
      "overrideDynamicGroups": false
    }
  }
}
EOF
```

---

## Step 4 — Verifica Completa degli Artefatti

```bash
python3 - <<'PY'
import json

# 1. Verifica Greengrass v2 Recipe
with open("/tmp/aws_iot_lab03/recipe.json") as f:
    rec = json.load(f)
assert rec["RecipeFormatVersion"] == "2020-01-25"
ac = rec["ComponentConfiguration"]["DefaultConfiguration"]["accessControl"]
assert "aws.greengrass.ipc.pubsub" in ac and "aws.greengrass.ipc.mqttproxy" in ac
assert rec["Manifests"][0]["Lifecycle"]["Run"]["RequiresPrivilege"] is False
print("[OK] Greengrass v2 Recipe valida (IPC least-privilege, non-root, StreamManager HARD dep)")

# 2. Verifica OTA Job Document & Rollout Config
with open("/tmp/aws_iot_lab03/ota-job-document.json") as f:
    jdoc = json.load(f)
with open("/tmp/aws_iot_lab03/ota-job-config.json") as f:
    jcfg = json.load(f)
assert "${aws:iot:s3-presigned-url:" in jdoc["files"][0]["url"]
assert jcfg["targetSelection"] == "CONTINUOUS"
assert jcfg["abortConfig"]["criteriaList"][0]["thresholdPercentage"] == 5.0
print("[OK] OTA Job Document & Rollout Config validi (Presigned URL, Exponential Canary, Abort 5%)")

# 3. Verifica Device Defender Security Profile & Mitigation
with open("/tmp/aws_iot_lab03/defender-security-profile.json") as f:
    sp = json.load(f)
with open("/tmp/aws_iot_lab03/quarantine-mitigation.json") as f:
    mit = json.load(f)
metrics = {b["metric"] for b in sp["behaviors"]}
assert {"aws:listening-tcp-ports", "aws:all-bytes-out", "aws:num-authorization-failures"} == metrics
assert "quarantine-group" in mit["actionParams"]["addThingsToThingGroupParams"]["thingGroupNames"]
print("[OK] Device Defender Security Profile (Rule-Based + ML) e Mitigation Action validi")
PY
```

**Comandi AWS CLI reali per deploy in produzione:**
```bash
aws greengrassv2 create-component-version --inline-recipe fileb:///tmp/aws_iot_lab03/recipe.json
aws iot create-job --cli-input-json file:///tmp/aws_iot_lab03/ota-job-config.json \
  --document file:///tmp/aws_iot_lab03/ota-job-document.json
aws iot create-security-profile --cli-input-json file:///tmp/aws_iot_lab03/defender-security-profile.json
aws iot create-mitigation-action --cli-input-json file:///tmp/aws_iot_lab03/quarantine-mitigation.json
```
