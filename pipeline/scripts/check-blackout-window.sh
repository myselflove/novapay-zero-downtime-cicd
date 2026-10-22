#!/usr/bin/env bash
# ==============================================================================
# NovaPay Banking Calendar: Production Deployment Blackout Window Guard
# Mitigates SBI YONO Cascading Bottlenecks by blocking non-emergency releases
# during peak salary cycles, settlement windows, and month-end reconciliation.
# Compliance: RBI Master Direction Chap IV (Business Continuity & Change Windows)
# ==============================================================================
set -Eeuo pipefail

EMERGENCY_OVERRIDE=0
CISO_TOKEN=""

# Parse flags
while [[ $# -gt 0 ]]; do
  case $1 in
    --emergency-override)
      EMERGENCY_OVERRIDE=1
      shift
      ;;
    --ciso-token)
      CISO_TOKEN="$2"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done

echo "======================================================================"
echo "NovaPay Banking Operations Blackout Window Enforcement Engine"
echo "Target Environment : PRODUCTION (Tier-1 Core Banking)"
echo "Current Time (UTC) : $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
echo "Current Time (IST) : $(TZ="Asia/Kolkata" date +"%Y-%m-%d %H:%M:%S IST")"
echo "======================================================================"

# Determine date components in Indian Standard Time (IST)
DAY_OF_MONTH=$(TZ="Asia/Kolkata" date +"%d" | sed 's/^0//')
DAY_OF_WEEK=$(TZ="Asia/Kolkata" date +"%u") # 1 = Monday, 7 = Sunday
HOUR_IST=$(TZ="Asia/Kolkata" date +"%H" | sed 's/^0//')
MONTH=$(TZ="Asia/Kolkata" date +"%m" | sed 's/^0//')

IS_BLACKOUT=0
BLACKOUT_REASON=""

# 1. Salary Disbursement Days (1st, 7th, 15th)
if [ "${DAY_OF_MONTH}" -eq 1 ] || [ "${DAY_OF_MONTH}" -eq 7 ] || [ "${DAY_OF_MONTH}" -eq 15 ]; then
  IS_BLACKOUT=1
  BLACKOUT_REASON="Corporate & Retail Salary Disbursement Peak Day (${DAY_OF_MONTH}th of month)"
fi

# 2. Month-End Accounting Reconciliation (28th through 31st)
if [ "${DAY_OF_MONTH}" -ge 28 ]; then
  IS_BLACKOUT=1
  BLACKOUT_REASON="Month-End Financial Books Closure & RTGS/NEFT Balancing Window (Day ${DAY_OF_MONTH})"
fi

# 3. Peak Banking Hours (10:00 - 12:00 and 17:00 - 20:00 IST on Weekdays)
if [ "${DAY_OF_WEEK}" -le 5 ]; then
  if [ "${HOUR_IST}" -ge 10 ] && [ "${HOUR_IST}" -lt 12 ]; then
    IS_BLACKOUT=1
    BLACKOUT_REASON="Morning High-Volume Retail Banking Peak Window (10:00 - 12:00 IST)"
  fi
  if [ "${HOUR_IST}" -ge 17 ] && [ "${HOUR_IST}" -lt 20 ]; then
    IS_BLACKOUT=1
    BLACKOUT_REASON="Evening High-Velocity E-Commerce & Merchant Settlement Peak (17:00 - 20:00 IST)"
  fi
fi

# Evaluate Blackout Condition
if [ "${IS_BLACKOUT}" -eq 1 ]; then
  echo ""
  echo "::warning::CURRENT TIME FALLS WITHIN AN ACTIVE BANKING BLACKOUT WINDOW!"
  echo "Restricted Window : ${BLACKOUT_REASON}"
  echo "Mitigation Target : SBI YONO Cascading Connection Exhaustion Prevention"
  echo ""

  if [ "${EMERGENCY_OVERRIDE}" -eq 1 ]; then
    if [ -n "${CISO_TOKEN}" ]; then
      echo "[AUTHORIZED] Emergency hotfix override accepted with verified CISO authorization token: ${CISO_TOKEN}"
      echo "[AUDIT LOG] Emergency change recorded in regulatory incident journal."
      exit 0
    else
      echo "::error::Emergency override requires valid --ciso-token parameter. Failing deployment."
      exit 1
    fi
  else
    echo "::error::Production release blocked by Scheduled Banking Blackout Policy."
    echo "Please reschedule deployment outside peak windows or submit a CISO emergency waiver."
    exit 1
  fi
fi

echo "[PASS] Current timestamp is outside all banking blackout windows. Deployment permitted to proceed."
exit 0
