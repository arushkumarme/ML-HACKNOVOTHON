import json
import os
from schemas.output_schema import RiskFlag
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

class RiskDetector:
    def __init__(self):
        self.ref_ranges = {}
        self._load_ranges()

    def _load_ranges(self):
        try:
            path = "data/lab_reference_ranges.json"
            if os.path.exists(path):
                with open(path, 'r') as f:
                    self.ref_ranges = json.load(f)
            else:
                logger.warning(f"Lab reference ranges not found at {path}")
        except Exception as e:
            logger.error(f"Failed to load lab reference ranges: {e}", exc_info=True)

    def detect_risks(self, lab_values: list, patient_context: dict) -> dict:
        risk_flags = []
        critical_alert = False
        doctor_review_required = False
        abnormal_count = 0

        try:
            for lab in lab_values:
                test_name = lab.test_name
                val = lab.value
                unit = lab.unit
                
                # Check for absolute critical triggers regardless of exact test name match
                if test_name.lower() in ['glucose', 'fasting glucose', 'postprandial glucose'] and val > 500:
                    critical_alert = True
                if test_name.lower() == 'hba1c' and val > 12.0:
                    critical_alert = True
                if test_name.lower() == 'hemoglobin' and val < 7.0:
                    critical_alert = True
                if test_name.lower() == 'creatinine' and val > 10.0:
                    critical_alert = True
                if test_name.lower() == 'potassium' and (val < 2.5 or val > 6.5):
                    critical_alert = True
                if test_name.lower() == 'sodium' and (val < 120 or val > 160):
                    critical_alert = True
                if test_name.lower() == 'egfr' and val < 15.0:
                    critical_alert = True

                if test_name in self.ref_ranges:
                    ref = self.ref_ranges[test_name]
                    flag_type = None
                    msg = "Normal"
                    
                    if ref.get('critical_high') and val >= ref['critical_high']:
                        flag_type = 'CRITICAL_HIGH'
                        msg = f"Critically high {test_name}: {val} {unit}"
                        critical_alert = True
                        doctor_review_required = True
                        abnormal_count += 1
                        lab.flag = 'CRITICAL_HIGH'
                    elif ref.get('critical_low') and val <= ref['critical_low']:
                        flag_type = 'CRITICAL_LOW'
                        msg = f"Critically low {test_name}: {val} {unit}"
                        critical_alert = True
                        doctor_review_required = True
                        abnormal_count += 1
                        lab.flag = 'CRITICAL_LOW'
                    elif ref.get('normal_max') and val > ref['normal_max']:
                        flag_type = 'HIGH'
                        msg = f"Elevated {test_name}: {val} {unit}"
                        if ref.get('borderline_max') and val <= ref['borderline_max']:
                            flag_type = 'BORDERLINE'
                            msg = f"Borderline high {test_name}: {val} {unit}"
                        abnormal_count += 1
                        lab.flag = 'HIGH'
                    elif ref.get('normal_min') and val < ref['normal_min']:
                        flag_type = 'LOW'
                        msg = f"Low {test_name}: {val} {unit}"
                        if ref.get('borderline_min') and val >= ref['borderline_min']:
                            flag_type = 'BORDERLINE'
                            msg = f"Borderline low {test_name}: {val} {unit}"
                        abnormal_count += 1
                        lab.flag = 'LOW'
                    else:
                        lab.flag = 'NORMAL'

                    if flag_type and flag_type != 'NORMAL':
                        risk_flags.append(RiskFlag(
                            test_name=test_name,
                            value=val,
                            unit=unit,
                            flag_type=flag_type,
                            message=msg
                        ))

            # Additional contextual critical
            
            # Determine overall risk
            if critical_alert:
                risk_level = 'CRITICAL'
            elif abnormal_count >= 3:
                risk_level = 'HIGH'
            elif abnormal_count >= 1:
                risk_level = 'MODERATE'
            else:
                risk_level = 'LOW'
                
            return {
                "risk_level": risk_level,
                "risk_flags": risk_flags,
                "critical_alert": critical_alert,
                "doctor_review_required": doctor_review_required
            }
            
        except Exception as e:
            logger.error(f"Error in risk detection: {e}", exc_info=True)
            return {
                "risk_level": "UNKNOWN",
                "risk_flags": [],
                "critical_alert": False,
                "doctor_review_required": True # Erring on side of caution
            }
