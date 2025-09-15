"""
Scientific Information Module for Dermatology AI Application
Contains research-based information about skin conditions, causes, and treatments
"""

from typing import Dict, List
import json

class SkinConditionDatabase:
    """
    Database of scientific information about skin conditions
    Based on current dermatological research and clinical studies
    """
    
    def __init__(self):
        self.conditions_data = self._initialize_conditions_database()
        self.causes_data = self._initialize_causes_database()
        self.treatments_data = self._initialize_treatments_database()
    
    def _initialize_conditions_database(self) -> Dict[str, Dict]:
        """
        Initialize comprehensive skin conditions database with scientific information
        """
        return {
            "acne_vulgaris": {
                "name": "Acne Vulgaris",
                "description": "A chronic inflammatory disorder of the pilosebaceous unit",
                "prevalence": "85% of people aged 12-24 years",
                "pathophysiology": [
                    "Increased sebum production",
                    "Follicular hyperkeratinization", 
                    "Bacterial colonization (Cutibacterium acnes)",
                    "Inflammatory response"
                ],
                "clinical_presentation": [
                    "Open comedones (blackheads)",
                    "Closed comedones (whiteheads)",
                    "Inflammatory papules",
                    "Pustules",
                    "Nodules",
                    "Cysts"
                ],
                "severity_grading": {
                    "mild": "Few inflammatory lesions (<20 comedones, <15 inflammatory lesions)",
                    "moderate": "Several inflammatory lesions (20-100 comedones, 15-50 inflammatory lesions)",
                    "severe": "Many inflammatory lesions (>100 comedones, >50 inflammatory lesions)"
                },
                "scientific_references": [
                    "Zaenglein AL, et al. Guidelines of care for the management of acne vulgaris. J Am Acad Dermatol. 2016;74(5):945-973.",
                    "Tan JKL, Bhate K. A global perspective on the epidemiology of acne. Br J Dermatol. 2015;172 Suppl 1:3-12."
                ]
            },
            
            "post_inflammatory_hyperpigmentation": {
                "name": "Post-Inflammatory Hyperpigmentation (PIH)",
                "description": "Darkening of skin following inflammatory conditions",
                "prevalence": "65% in patients with darker skin types after acne",
                "pathophysiology": [
                    "Inflammatory mediator release",
                    "Melanocyte stimulation",
                    "Increased melanin production",
                    "Melanin transfer to keratinocytes"
                ],
                "risk_factors": [
                    "Darker skin types (Fitzpatrick IV-VI)",
                    "Severe inflammatory acne",
                    "Picking or squeezing lesions",
                    "Sun exposure"
                ],
                "scientific_references": [
                    "Davis EC, Callender VD. Postinflammatory hyperpigmentation: a review of the epidemiology, clinical features, and treatment options in skin of color. J Clin Aesthet Dermatol. 2010;3(7):20-31."
                ]
            },
            
            "seborrheic_dermatitis": {
                "name": "Seborrheic Dermatitis",
                "description": "Chronic inflammatory skin condition affecting sebaceous gland-rich areas",
                "prevalence": "1-3% of general population, higher in immunocompromised patients",
                "pathophysiology": [
                    "Malassezia yeast overgrowth",
                    "Altered sebum composition",
                    "Host inflammatory response",
                    "Genetic predisposition"
                ],
                "clinical_presentation": [
                    "Erythematous patches with greasy scales",
                    "Pruritus",
                    "Facial involvement (nasolabial folds, eyebrows, beard area)",
                    "Scalp involvement (dandruff)"
                ],
                "scientific_references": [
                    "Borda LJ, Wikramanayake TC. Seborrheic dermatitis and dandruff: a comprehensive review. J Clin Investig Dermatol. 2015;3(2):10."
                ]
            },
            
            "melasma": {
                "name": "Melasma",
                "description": "Acquired hyperpigmentation disorder predominantly affecting women",
                "prevalence": "10-15% of pregnant women, 1.5-33.3% in general population",
                "pathophysiology": [
                    "UV radiation exposure",
                    "Hormonal influences (estrogen, progesterone)",
                    "Genetic predisposition",
                    "Increased melanogenesis"
                ],
                "clinical_presentation": [
                    "Symmetric brown patches",
                    "Facial distribution (centrofacial, malar, mandibular patterns)",
                    "Well-demarcated borders",
                    "Worsening with sun exposure"
                ],
                "scientific_references": [
                    "Handel AC, et al. Melasma: a clinical and epidemiological review. An Bras Dermatol. 2014;89(5):771-82."
                ]
            }
        }
    
    def _initialize_causes_database(self) -> Dict[str, Dict]:
        """
        Initialize database of skin condition causes based on scientific research
        """
        return {
            "hormonal_factors": {
                "description": "Hormonal influences on skin health and condition development",
                "mechanisms": [
                    "Androgen stimulation of sebaceous glands",
                    "Estrogen effects on melanogenesis",
                    "Insulin-like growth factor effects",
                    "Thyroid hormone influences"
                ],
                "conditions_affected": ["acne_vulgaris", "melasma", "hirsutism"],
                "life_stages": {
                    "puberty": "Androgen surge leads to increased sebum production",
                    "menstrual_cycle": "Cyclical hormonal changes affect acne severity",
                    "pregnancy": "Estrogen and progesterone changes cause pigmentation",
                    "menopause": "Decreased estrogen affects skin structure and function"
                },
                "scientific_evidence": [
                    "Chen W, et al. The role of stress in acne. Inflamm Allergy Drug Targets. 2018;17(3):193-199.",
                    "Kang S, et al. Fitzpatrick's Dermatology, 9th Edition. McGraw-Hill Education; 2019."
                ]
            },
            
            "genetic_factors": {
                "description": "Hereditary components contributing to skin conditions",
                "mechanisms": [
                    "Sebaceous gland sensitivity to hormones",
                    "Inflammatory response variations",
                    "Barrier function differences",
                    "Melanin production patterns"
                ],
                "inheritance_patterns": {
                    "acne": "Polygenic inheritance with 80% heritability",
                    "atopic_dermatitis": "Complex inheritance with multiple susceptibility genes",
                    "psoriasis": "Strong genetic component with HLA associations"
                },
                "key_genes": [
                    "FGFR2 (fibroblast growth factor receptor 2)",
                    "SELL (selectin L)",
                    "CYP1A1 (cytochrome P450 family 1)",
                    "MC1R (melanocortin 1 receptor)"
                ],
                "scientific_evidence": [
                    "He L, et al. Two new susceptibility loci for acne vulgaris identified by a genome-wide association study. J Invest Dermatol. 2014;134(8):2248-2250."
                ]
            },
            
            "environmental_factors": {
                "description": "External factors influencing skin health and condition development",
                "categories": {
                    "uv_radiation": {
                        "effects": [
                            "DNA damage",
                            "Inflammatory response",
                            "Melanogenesis stimulation",
                            "Immunosuppression"
                        ],
                        "conditions": ["photoaging", "melasma", "actinic_keratosis"]
                    },
                    "pollution": {
                        "effects": [
                            "Oxidative stress",
                            "Inflammatory response",
                            "Barrier function impairment",
                            "Premature aging"
                        ],
                        "pollutants": ["PM2.5", "PM10", "ozone", "nitrogen dioxide"]
                    },
                    "climate": {
                        "humidity_effects": "Low humidity impairs barrier function",
                        "temperature_effects": "Heat increases sebum production",
                        "seasonal_variation": "Acne often worsens in summer, improves in winter"
                    }
                },
                "scientific_evidence": [
                    "Krutmann J, et al. The skin aging exposome. J Dermatol Sci. 2017;85(3):152-161.",
                    "Puri P, et al. Effects of air pollution on the skin: A review. Indian J Dermatol Venereol Leprol. 2017;83(4):415-423."
                ]
            },
            
            "nutritional_factors": {
                "description": "Dietary influences on skin health backed by scientific research",
                "macronutrients": {
                    "carbohydrates": {
                        "high_glycemic_index": "Associated with increased acne severity",
                        "mechanism": "IGF-1 and insulin pathway activation",
                        "evidence": "Multiple observational and intervention studies"
                    },
                    "proteins": {
                        "dairy_products": "Potential acne trigger in some individuals",
                        "mechanism": "Hormones and bioactive peptides in milk",
                        "evidence": "Meta-analyses show modest association"
                    },
                    "fats": {
                        "omega3_fatty_acids": "Anti-inflammatory effects",
                        "omega6_fatty_acids": "Pro-inflammatory when excessive",
                        "balance_importance": "Omega-6:Omega-3 ratio affects inflammation"
                    }
                },
                "micronutrients": {
                    "zinc": {
                        "role": "Anti-inflammatory, wound healing",
                        "deficiency_effects": "Impaired immune function, delayed healing",
                        "sources": "Meat, seafood, legumes, seeds"
                    },
                    "vitamin_d": {
                        "role": "Immune modulation, antimicrobial peptide production",
                        "deficiency_effects": "Increased infection risk, impaired healing",
                        "sources": "Sun exposure, fatty fish, fortified foods"
                    },
                    "vitamin_a": {
                        "role": "Cell differentiation, sebum regulation",
                        "deficiency_effects": "Hyperkeratinization, impaired immunity",
                        "sources": "Liver, colorful vegetables, dairy"
                    }
                },
                "scientific_evidence": [
                    "Baldwin H, Tan J. Effects of diet on acne and its response to treatment. Am J Clin Dermatol. 2021;22(1):55-65.",
                    "Melnik BC. Linking diet to acne metabolomics, inflammation, and comedogenesis: an update. Clin Cosmet Investig Dermatol. 2015;8:371-88."
                ]
            },
            
            "stress_factors": {
                "description": "Psychological stress effects on skin health with scientific backing",
                "mechanisms": {
                    "hpa_axis": "Hypothalamic-pituitary-adrenal axis activation",
                    "cortisol_effects": [
                        "Increased sebum production",
                        "Impaired barrier function",
                        "Delayed wound healing",
                        "Immune suppression"
                    ],
                    "neuropeptides": "Substance P and other stress mediators affect skin",
                    "inflammatory_response": "Stress-induced cytokine release"
                },
                "conditions_affected": [
                    "Acne vulgaris",
                    "Atopic dermatitis",
                    "Psoriasis",
                    "Alopecia areata",
                    "Chronic urticaria"
                ],
                "evidence_types": [
                    "Student exam stress studies",
                    "Occupational stress research",
                    "PTSD and skin condition correlations",
                    "Meditation intervention studies"
                ],
                "scientific_evidence": [
                    "Chen Y, Lyga J. Brain-skin connection: stress, inflammation and skin aging. Inflamm Allergy Drug Targets. 2014;13(3):177-90.",
                    "Chiu A, et al. The response of skin disease to stress: changes in the severity of acne vulgaris as affected by examination stress. Arch Dermatol. 2003;139(7):897-900."
                ]
            }
        }
    
    def _initialize_treatments_database(self) -> Dict[str, Dict]:
        """
        Initialize evidence-based treatment information database
        """
        return {
            "topical_treatments": {
                "retinoids": {
                    "mechanism": "Normalize follicular keratinization, anti-inflammatory",
                    "types": ["tretinoin", "adapalene", "tazarotene"],
                    "efficacy": "First-line therapy for comedonal and inflammatory acne",
                    "side_effects": ["Irritation", "Dryness", "Photosensitivity"],
                    "evidence_level": "Level 1 evidence from multiple RCTs"
                },
                "benzoyl_peroxide": {
                    "mechanism": "Antimicrobial, comedolytic, anti-inflammatory",
                    "concentrations": ["2.5%", "5%", "10%"],
                    "efficacy": "Effective against C. acnes, prevents resistance",
                    "side_effects": ["Bleaching", "Irritation", "Contact dermatitis"],
                    "evidence_level": "Level 1 evidence"
                },
                "antibiotics": {
                    "mechanism": "Antimicrobial and anti-inflammatory",
                    "types": ["clindamycin", "erythromycin"],
                    "efficacy": "Moderate effectiveness, best with combination therapy",
                    "resistance_concern": "Monotherapy leads to bacterial resistance",
                    "evidence_level": "Level 1 evidence for combination therapy"
                }
            },
            
            "systemic_treatments": {
                "oral_antibiotics": {
                    "first_line": ["doxycycline", "minocycline"],
                    "mechanism": "Anti-inflammatory and antimicrobial",
                    "duration": "Typically 3-4 months maximum",
                    "side_effects": ["GI upset", "Photosensitivity", "Vestibular effects"],
                    "evidence_level": "Level 1 evidence"
                },
                "hormonal_therapy": {
                    "types": ["Combined oral contraceptives", "Spironolactone"],
                    "mechanism": "Androgen blockade",
                    "candidates": "Women with hormonal acne patterns",
                    "efficacy": "Effective for hormonally-driven acne",
                    "evidence_level": "Level 1-2 evidence"
                },
                "isotretinoin": {
                    "mechanism": "Reduces sebum production, normalizes keratinization",
                    "indication": "Severe nodulocystic acne, treatment-resistant acne",
                    "efficacy": "80-90% clear or nearly clear",
                    "monitoring": "Regular lab monitoring required",
                    "evidence_level": "Level 1 evidence"
                }
            },
            
            "emerging_treatments": {
                "light_therapies": {
                    "blue_light": "Targets C. acnes porphyrins",
                    "red_light": "Anti-inflammatory effects",
                    "pdt": "Photodynamic therapy with photosensitizers",
                    "evidence_level": "Level 2-3 evidence"
                },
                "chemical_peels": {
                    "types": ["Salicylic acid", "Glycolic acid", "TCA"],
                    "mechanism": "Exfoliation, comedolytic",
                    "efficacy": "Adjunctive therapy for comedonal acne",
                    "evidence_level": "Level 2-3 evidence"
                }
            }
        }
    
    def get_condition_info(self, condition: str) -> Dict:
        """Get comprehensive information about a specific skin condition"""
        return self.conditions_data.get(condition, {})
    
    def get_cause_info(self, cause_category: str) -> Dict:
        """Get information about specific cause categories"""
        return self.causes_data.get(cause_category, {})
    
    def get_treatment_info(self, treatment_category: str) -> Dict:
        """Get evidence-based treatment information"""
        return self.treatments_data.get(treatment_category, {})
    
    def get_condition_recommendations(self, detected_conditions: List[str]) -> Dict[str, List[str]]:
        """
        Generate evidence-based recommendations for detected conditions
        """
        recommendations = {
            "immediate_care": [],
            "professional_consultation": [],
            "lifestyle_modifications": [],
            "monitoring": []
        }
        
        for condition in detected_conditions:
            if condition in ["acne", "pimples", "inflammatory_lesions"]:
                recommendations["immediate_care"].extend([
                    "Use gentle, non-comedogenic cleansers twice daily",
                    "Apply topical retinoid (adapalene 0.1% available OTC)",
                    "Consider benzoyl peroxide 2.5% for antimicrobial effect"
                ])
                recommendations["professional_consultation"].append(
                    "Consult dermatologist if >20 inflammatory lesions present"
                )
                recommendations["lifestyle_modifications"].extend([
                    "Avoid dairy products and high-glycemic foods",
                    "Manage stress through meditation or exercise",
                    "Ensure adequate sleep (7-9 hours nightly)"
                ])
                recommendations["monitoring"].append(
                    "Track acne severity weekly using standardized scales"
                )
            
            elif condition in ["hyperpigmentation", "dark_spots"]:
                recommendations["immediate_care"].extend([
                    "Apply broad-spectrum SPF 30+ sunscreen daily",
                    "Use vitamin C serum in morning routine",
                    "Consider hydroquinone 2% for spot treatment"
                ])
                recommendations["professional_consultation"].append(
                    "Dermatology referral for persistent pigmentation >6 months"
                )
        
        # Remove duplicates
        for key in recommendations:
            recommendations[key] = list(set(recommendations[key]))
        
        return recommendations
    
    def export_scientific_summary(self, filename: str = "skin_science_summary.json"):
        """Export complete scientific database to JSON file"""
        complete_data = {
            "conditions": self.conditions_data,
            "causes": self.causes_data,
            "treatments": self.treatments_data,
            "metadata": {
                "version": "1.0",
                "last_updated": "2024",
                "evidence_levels": {
                    "Level 1": "Systematic review/meta-analysis of RCTs",
                    "Level 2": "Individual RCT",
                    "Level 3": "Case-control or cohort studies",
                    "Level 4": "Case series or expert opinion"
                }
            }
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(complete_data, f, indent=2, ensure_ascii=False)
        
        return f"Scientific summary exported to {filename}"


# Usage example
if __name__ == "__main__":
    db = SkinConditionDatabase()
    
    # Example: Get acne information
    acne_info = db.get_condition_info("acne_vulgaris")
    print("Acne Vulgaris Information:")
    print(f"Prevalence: {acne_info.get('prevalence')}")
    print(f"Pathophysiology: {acne_info.get('pathophysiology')}")
    
    # Example: Get recommendations for detected conditions
    detected = ["acne", "hyperpigmentation"]
    recommendations = db.get_condition_recommendations(detected)
    print("\nRecommendations:", recommendations)
    
    # Export complete database
    db.export_scientific_summary()