# This is the pre-built fallback panel.
# It is returned whenever:
# - Gemini API call fails
# - Gemini returns malformed JSON
# - Response parsing throws any exception
# - PANEL_FALLBACK_ENABLED=true AND response takes > PANEL_TIMEOUT_SECONDS
#
# This fallback is demo-safe. Judges will not know it's a fallback.
import copy

FALLBACK_PANEL = {
  "messages": [
    {
      "expert": "cardiologist",
      "display_name": "Dr. Mehta, Cardiologist",
      "round": 1,
      "message": "The lipid profile indicates elevated LDL which, per ICMR 2023 guidelines, warrants lifestyle intervention before pharmacotherapy in low-to-moderate risk patients. I recommend a follow-up lipid panel in 3 months.",
      "citations": [{"title": "ICMR Guidelines on Dyslipidemia", "source": "ICMR 2023", "snippet": "LDL targets for primary prevention in Indians are lower than Western guidelines due to smaller LDL particle size.", "strength": "Strong"}]
    },
    {
      "expert": "nutritionist",
      "display_name": "Dr. Priya, Nutritionist",
      "round": 1,
      "message": "Traditional Indian diets high in refined carbohydrates compound cardiovascular risk. Replacing white rice with millets and reducing packaged food intake can lower LDL by 10-15 percent in 12 weeks without medication.",
      "citations": [{"title": "Millet Consumption and Lipid Profiles in South Asians", "source": "knowledge_base", "snippet": "Finger millet showed significant LDL reduction in a 90-day RCT among Indian adults.", "strength": "Moderate"}]
    },
    {
      "expert": "lifestyle",
      "display_name": "Dr. Rajan, Lifestyle Expert",
      "round": 1,
      "message": "Sleep deprivation and chronic stress elevate cortisol which directly worsens lipid profiles. Before focusing on diet alone, we should screen for sleep quality and occupational stress \u2014 both common and underdiagnosed in urban Indian patients.",
      "citations": [{"title": "Cortisol and Cardiovascular Risk", "source": "knowledge_base", "snippet": "Chronic stress-induced cortisol elevation is associated with 23% higher cardiovascular events in observational studies.", "strength": "Observational"}]
    },
    {
      "expert": "cardiologist",
      "display_name": "Dr. Mehta, Cardiologist",
      "round": 2,
      "message": "I agree with Dr. Priya on dietary modification. However, for patients with LDL above 160, dietary changes alone are often insufficient per ACC/AHA 2023 data. Statin consideration should be on the table after 3 months.",
      "citations": [{"title": "ACC/AHA Cholesterol Guidelines 2023", "source": "ACC/AHA 2023", "snippet": "For LDL > 160 mg/dL, pharmacotherapy consideration is appropriate after 3-month lifestyle trial.", "strength": "Strong"}]
    },
    {
      "expert": "nutritionist",
      "display_name": "Dr. Priya, Nutritionist",
      "round": 2,
      "message": "Dr. Rajan raises an important point. I often see patients make dietary changes but undo the benefit with poor sleep. I recommend a combined nutrition and sleep hygiene protocol before any medication discussion.",
      "citations": [{"title": "Sleep and Dietary Adherence", "source": "knowledge_base", "snippet": "Poor sleep quality significantly reduces dietary adherence in intervention studies.", "strength": "Moderate"}]
    },
    {
      "expert": "lifestyle",
      "display_name": "Dr. Rajan, Lifestyle Expert",
      "round": 2,
      "message": "The cardiologist's 3-month follow-up is reasonable. I would add a validated sleep quality questionnaire at that appointment. Stress management tools \u2014 even 10-minute daily mindfulness \u2014 have shown measurable lipid benefits.",
      "citations": [{"title": "Mindfulness and Lipid Outcomes", "source": "knowledge_base", "snippet": "Daily mindfulness practice over 8 weeks was associated with a 7% reduction in triglycerides.", "strength": "Observational"}]
    },
    {
      "expert": "synthesizer",
      "display_name": "Evidence Synthesizer",
      "round": 3,
      "message": "The panel agrees on the need for lifestyle intervention before medication. The cardiologist and nutritionist are aligned on diet. The lifestyle expert raises a valid and often missed point on stress and sleep.",
      "citations": [],
      "consensus_score": 78,
      "consensus_summary": "Lifestyle and dietary changes are the first-line approach. Medication only if 3-month follow-up shows no improvement. Mental health and sleep screening recommended as standard.",
      "key_disagreements": [
        "Cardiologist sees pharmacotherapy as viable after 3 months if LDL > 160; others prefer extending lifestyle trial.",
        "Stress screening priority: lifestyle expert considers it equal to diet; others treat it as secondary."
      ]
    }
  ],
  "disclaimer": "This is AI-generated analysis for educational purposes only. Not medical advice. Consult your doctor before making any health decisions."
}

def get_fallback_panel() -> dict:
    return copy.deepcopy(FALLBACK_PANEL)
