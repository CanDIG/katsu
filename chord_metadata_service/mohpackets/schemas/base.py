from typing import Annotated, List, Optional

from ninja import Field, Schema
from ninja.orm import create_schema

from chord_metadata_service.mohpackets.models import (
    Biomarker,
    Comorbidity,
    Donor,
    Exposure,
    FollowUp,
    PrimaryDiagnosis,
    Program,
    Radiation,
    RadiopharmaceuticalTherapy,
    SampleRegistration,
    Specimen,
    Surgery,
    SystemicTherapy,
    Treatment,
)
from chord_metadata_service.mohpackets.permissible_values import (
    COMORBIDITY_REGEX,
    ID_REGEX,
    MORPHOLOGY_REGEX,
    TOPOGRAPHY_REGEX,
    URL_REGEX,
    BasisOfDiagnosisEnum,
    CauseOfDeathEnum,
    CellsMeasureMethodEnum,
    ConfirmedDiagnosisTumourEnum,
    ContextEnum,
    DateResolutionEnum,
    DiseaseStatusFollowupEnum,
    DosageUnitsEnum,
    DrugDoseUnitsEnum,
    DrugReferenceDbEnum,
    ErPrHpvStatusEnum,
    GenderEnum,
    Her2StatusEnum,
    HpvStrainEnum,
    LostToFollowUpEnum,
    LostToFollowupReasonEnum,
    LymphovascularInvasionEnum,
    MalignancyLateralityEnum,
    MarginsStatusEnum,
    MassUnitUcumEnum,
    MissingReasonEnum,
    MissingReasonNotApplicableEnum,
    MCategoryEnum,
    NCategoryEnum,
    PancanCohortEnum,
    PercentCellsRangeEnum,
    PerineuralInvasionEnum,
    PrimaryDiagnosisLateralityEnum,
    PrimarySiteEnum,
    ProgressionStatusMethodEnum,
    RadiationAnatomicalSiteEnum,
    RadiationTherapyModalityEnum,
    RadionuclideEnum,
    RelapseTypeEnum,
    SampleTypeEnum,
    SexAtBirthEnum,
    SmokingStatusEnum,
    SpecimenLateralityEnum,
    SpecimenProcessingEnum,
    SpecimenTissueSourceEnum,
    SpecimenTypeEnum,
    StageGroupEnum,
    StatusEnum,
    StorageEnum,
    SurgeryLocationEnum,
    SurgeryReferenceDatabaseEnum,
    SystemicTherapyTypeEnum,
    TCategoryEnum,
    TherapyTypeEnum,
    TobaccoTypeEnum,
    TreatmentIntentEnum,
    TreatmentResponseEnum,
    TreatmentResponseMethodEnum,
    TreatmentSettingEnum,
    TreatmentStatusEnum,
    TreatmentTypeEnum,
    TumourClassificationEnum,
    TumourDesginationEnum,
    TumourFocalityEnum,
    TumourGradeEnum,
    TumourGradingSystemEnum,
    TumourStagingSystemEnum,
    uBooleanEnum,
    uBooleanNotApplicableEnum,
    uBooleanNotAvailableEnum
)

"""
Module containing base schemas for clinical data models.

All fields are derived from the model, excluding 'uuid'.
Basic validations, such as regex and permissible choices, are included.

Author: Son Chau
"""

########################################
#                                      #
#           BASE SCHEMA                #
#                                      #
########################################


class DateInterval(Schema):
    day_interval: Optional[int] = Field(
        None, description="number of days since first diagnosis"
    )
    month_interval: int = Field(
        ..., description="number of months since first diagnosis"
    )


BaseProgramSchema = create_schema(
    Program,
    name="BaseProgramSchema",
    custom_fields=[
        ("program_id", str, Field(pattern=ID_REGEX, max_length=64)),
        ("status", Optional[StatusEnum], None),
        ("context", Optional[ContextEnum], None),
        ("pancan_cohort", Optional[PancanCohortEnum], None),
        ("principal_investigators", List[str], None),
        ("lead_organizations", List[str], None),
        ("collaborators", Optional[List[str]], None),
        ("funding_sources", List[str], None),
        ("publication_links", Optional[List[Annotated[str, Field(pattern=URL_REGEX, max_length=255)]]], None),
        ("program_url", Optional[str], Field(None, max_length=255, pattern=URL_REGEX)),
    ],
)

# Schema for partial updates of a Program's clinical fields.
# program_id is immutable (path param) and metadata is excluded on purpose:
# users may update clinical fields but never the metadata field.
ProgramUpdateSchema = create_schema(
    Program,
    name="ProgramUpdateSchema",
    exclude=["program_id", "metadata", "created", "updated"],
    custom_fields=[
        ("status", Optional[StatusEnum], None),
        ("context", Optional[ContextEnum], None),
        ("pancan_cohort", Optional[PancanCohortEnum], None),
        ("principal_investigators", List[str], None),
        ("lead_organizations", List[str], None),
        ("collaborators", Optional[List[str]], None),
        ("funding_sources", List[str], None),
        ("publication_links", Optional[List[Annotated[str, Field(pattern=URL_REGEX, max_length=255)]]], None),
        ("program_url", Optional[str], Field(None, max_length=255, pattern=URL_REGEX)),
    ],
)

BaseDonorSchema = create_schema(
    Donor,
    name="BaseDonorSchema",
    exclude=["uuid", "program_id"],
    custom_fields=[
        ("submitter_donor_id", str, Field(pattern=ID_REGEX, max_length=64)),
        ("gender", Optional[GenderEnum], None),
        ("sex_at_birth", Optional[SexAtBirthEnum], None),
        ("is_deceased", Optional[uBooleanEnum], None),
        ("date_of_birth", Optional[DateInterval], None),
        ("date_of_birth_missing_reason", Optional[MissingReasonEnum], None),
        ("date_of_death", Optional[DateInterval], None),
        ("date_of_death_missing_reason", Optional[MissingReasonNotApplicableEnum], None),
        ("date_of_death_is_estimated", Optional[uBooleanNotApplicableEnum], None),
        ("date_resolution", Optional[DateResolutionEnum], None),
        ("cause_of_death", Optional[CauseOfDeathEnum], None),
        ("lost_to_follow_up", Optional[LostToFollowUpEnum], None),
        ("lost_to_followup_reason", Optional[LostToFollowupReasonEnum], None),
    ],
)

BasePrimaryDiagnosisSchema = create_schema(
    PrimaryDiagnosis,
    name="BasePrimaryDiagnosisSchema",
    exclude=["uuid", "donor_uuid", "submitter_donor_id", "program_id"],
    custom_fields=[
        (
            "submitter_primary_diagnosis_id",
            str,
            Field(pattern=ID_REGEX, max_length=64),
        ),
        ("date_of_diagnosis", Optional[DateInterval], None),
        ("date_of_diagnosis_missing_reason", Optional[MissingReasonEnum], None),
        (
            "cancer_type_code",
            Optional[str],
            Field(None, max_length=32, pattern=COMORBIDITY_REGEX),
        ),
        ("primary_site", Optional[PrimarySiteEnum], None),
        ("basis_of_diagnosis", Optional[BasisOfDiagnosisEnum], None),
        ("laterality", Optional[PrimaryDiagnosisLateralityEnum], None),
        ("clinical_tumour_staging_system", Optional[TumourStagingSystemEnum], None),
        ("clinical_t_category", Optional[TCategoryEnum], None),
        ("clinical_n_category", Optional[NCategoryEnum], None),
        ("clinical_m_category", Optional[MCategoryEnum], None),
        ("clinical_stage_group", Optional[StageGroupEnum], None),
        ("pathological_tumour_staging_system", Optional[TumourStagingSystemEnum], None),
        ("pathological_t_category", Optional[TCategoryEnum], None),
        ("pathological_n_category", Optional[NCategoryEnum], None),
        ("pathological_m_category", Optional[MCategoryEnum], None),
        ("pathological_stage_group", Optional[StageGroupEnum], None),
    ],
)

BaseSpecimenSchema = create_schema(
    Specimen,
    name="BaseSpecimenSchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_primary_diagnosis_id",
        "primary_diagnosis_uuid",
    ],
    custom_fields=[
        ("submitter_specimen_id", str, Field(pattern=ID_REGEX, max_length=64)),
        ("specimen_collection_date", Optional[DateInterval], None),
        ("specimen_collection_date_missing_reason", Optional[MissingReasonEnum], None),
        ("specimen_type", Optional[SpecimenTypeEnum], None),
        ("specimen_tissue_source", Optional[SpecimenTissueSourceEnum], None),
        ("tumour_normal_designation", Optional[TumourDesginationEnum], None),
        (
            "specimen_anatomic_location",
            Optional[str],
            Field(None, max_length=32, pattern=TOPOGRAPHY_REGEX),
        ),
        (
            "tumour_histological_type",
            Optional[str],
            Field(None, max_length=128, pattern=MORPHOLOGY_REGEX),
        ),
        (
            "reference_pathology_confirmed_diagnosis",
            Optional[ConfirmedDiagnosisTumourEnum],
            None,
        ),
        (
            "reference_pathology_confirmed_tumour_presence",
            Optional[ConfirmedDiagnosisTumourEnum],
            None,
        ),
        ("tumour_grading_system", Optional[TumourGradingSystemEnum], None),
        ("tumour_grade", Optional[TumourGradeEnum], None),
        ("percent_tumour_cells_range", Optional[PercentCellsRangeEnum], None),
        (
            "percent_tumour_cells_measurement_method",
            Optional[CellsMeasureMethodEnum],
            None,
        ),
        ("specimen_storage", Optional[StorageEnum], None),
        ("specimen_processing", Optional[SpecimenProcessingEnum], None),
        ("specimen_laterality", Optional[SpecimenLateralityEnum], None),
    ],
)

BaseSampleRegistrationSchema = create_schema(
    SampleRegistration,
    name="BaseSampleRegistrationSchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_specimen_id",
        "specimen_uuid",
    ],
    custom_fields=[
        ("submitter_sample_id", str, Field(pattern=ID_REGEX, max_length=64)),
        ("sample_type", Optional[SampleTypeEnum], None),
    ],
)

BaseTreatmentSchema = create_schema(
    Treatment,
    name="BaseTreatmentSchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_primary_diagnosis_id",
        "primary_diagnosis_uuid",
    ],
    custom_fields=[
        (
            "submitter_treatment_id",
            str,
            Field(pattern=ID_REGEX, max_length=64),
        ),
        ("treatment_type", Optional[List[TreatmentTypeEnum]], None),
        ("is_primary_treatment", Optional[uBooleanNotApplicableEnum], None),
        ("treatment_start_date", Optional[DateInterval], None),
        ("treatment_start_date_missing_reason", Optional[MissingReasonNotApplicableEnum], None),
        ("treatment_end_date", Optional[DateInterval], None),
        ("treatment_end_date_missing_reason", Optional[MissingReasonNotApplicableEnum], None),
        ("treatment_intent", Optional[TreatmentIntentEnum], None),
        ("treatment_setting", Optional[TreatmentSettingEnum], None),
        (
            "response_to_treatment_criteria_method",
            Optional[TreatmentResponseMethodEnum],
            None,
        ),
        ("response_to_treatment", Optional[TreatmentResponseEnum], None),
        ("status_of_treatment", Optional[TreatmentStatusEnum], None),
    ],
)

BaseSystemicTherapySchema = create_schema(
    SystemicTherapy,
    name="BaseSystemicTherapySchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_treatment_id",
        "treatment_uuid",
    ],
    custom_fields=[
        ("systemic_therapy_type", Optional[SystemicTherapyTypeEnum], None),
        ("start_date", Optional[DateInterval], None),
        ("start_date_missing_reason", Optional[MissingReasonEnum], None),
        ("end_date", Optional[DateInterval], None),
        ("end_date_missing_reason", Optional[MissingReasonNotApplicableEnum], None),
        ("drug_reference_database", Optional[DrugReferenceDbEnum], None),
        ("drug_dose_units", Optional[DosageUnitsEnum], None),
        ("days_per_cycle_missing_reason", Optional[MissingReasonEnum], None),
        ("number_of_cycles_missing_reason", Optional[MissingReasonEnum], None),
        ("prescribed_cumulative_drug_dose_missing_reason", Optional[MissingReasonEnum], None),
        ("actual_cumulative_drug_dose_missing_reason", Optional[MissingReasonEnum], None),
    ],
)

BaseRadiopharmaceuticalTherapySchema = create_schema(
    RadiopharmaceuticalTherapy,
    name="BaseRadiopharmaceuticalTherapySchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_treatment_id",
        "treatment_uuid",
    ],
    custom_fields=[
        # rxnorm_code not validated
        # agent_name not validated
        ("radionuclide", Optional[RadionuclideEnum], None),
        ("start_date", Optional[DateInterval], None),
        ("start_date_missing_reason", Optional[MissingReasonEnum], None),
        ("end_date", Optional[DateInterval], None),
        ("end_date_missing_reason", Optional[MissingReasonNotApplicableEnum], None),
        ("cumulative_drug_dose_missing_reason", Optional[MissingReasonEnum], None),
        ("drug_dose_units", Optional[DrugDoseUnitsEnum], None),
        ("mass_value_missing_reason", Optional[MissingReasonEnum], None),
        ("mass_unit_ucum", Optional[MassUnitUcumEnum], None),
        ("number_of_cycles_missing_reason", Optional[MissingReasonEnum], None),
    ],
)

BaseRadiationSchema = create_schema(
    Radiation,
    name="BaseRadiationSchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_treatment_id",
        "treatment_uuid",
    ],
    custom_fields=[
        ("radiation_therapy_modality", Optional[RadiationTherapyModalityEnum], None),
        ("radiation_therapy_type", Optional[TherapyTypeEnum], None),
        ("anatomical_site_irradiated", Optional[RadiationAnatomicalSiteEnum], None),
        ("radiation_boost", Optional[uBooleanNotAvailableEnum], None),
        ("radiation_therapy_fractions_missing_reason", Optional[MissingReasonEnum], None),
        ("radiation_therapy_dosage_missing_reason", Optional[MissingReasonEnum], None),
    ],
)


BaseSurgerySchema = create_schema(
    Surgery,
    name="BaseSurgerySchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_treatment_id",
        "treatment_uuid",
    ],
    custom_fields=[
        ("surgery_reference_database", Optional[SurgeryReferenceDatabaseEnum], None),
        (
            "surgery_site",
            Optional[str],
            Field(None, pattern=TOPOGRAPHY_REGEX, max_length=255),
        ),
        ("surgery_location", Optional[SurgeryLocationEnum], None),
        ("tumour_length_missing_reason", Optional[MissingReasonEnum], None),
        ("tumour_width_missing_reason", Optional[MissingReasonEnum], None),
        ("greatest_dimension_tumour_missing_reason", Optional[MissingReasonEnum], None),
        ("tumour_focality", Optional[TumourFocalityEnum], None),
        ("residual_tumour_classification", Optional[TumourClassificationEnum], None),
        ("margins_status", Optional[MarginsStatusEnum], None),
        ("lymphovascular_invasion", Optional[LymphovascularInvasionEnum], None),
        ("perineural_invasion", Optional[PerineuralInvasionEnum], None),
    ],
)

BaseFollowUpSchema = create_schema(
    FollowUp,
    name="BaseFollowUpSchema",
    exclude=[
        "uuid",
        "donor_uuid",
        "submitter_donor_id",
        "program_id",
        "submitter_treatment_id",
        "submitter_primary_diagnosis_id",
        "primary_diagnosis_uuid",
        "treatment_uuid",
    ],
    custom_fields=[
        (
            "submitter_follow_up_id",
            str,
            Field(pattern=ID_REGEX, max_length=64),
        ),
        ("date_of_followup", Optional[DateInterval], None),
        ("date_of_followup_missing_reason", Optional[MissingReasonEnum], None),
        ("disease_status_at_followup", Optional[DiseaseStatusFollowupEnum], None),
        ("relapse_type", Optional[RelapseTypeEnum], None),
        ("date_of_relapse", Optional[DateInterval], None),
        ("date_of_relapse_missing_reason", Optional[MissingReasonEnum], None),
        (
            "method_of_progression_status",
            Optional[List[ProgressionStatusMethodEnum]],
            None,
        ),
        (
            "anatomic_site_progression_or_recurrence",
            Optional[List[Annotated[str, Field(pattern=TOPOGRAPHY_REGEX, max_length=255)]]],
            None,
        ),
    ],
)

BaseBiomarkerSchema = create_schema(
    Biomarker,
    name="BaseBiomarkerSchema",
    exclude=["uuid", "donor_uuid", "submitter_donor_id", "program_id"],
    custom_fields=[
        ("test_date", Optional[DateInterval], None),
        ("test_date_missing_reason", Optional[MissingReasonEnum], None),
        ("psa_level_missing_reason", Optional[MissingReasonEnum], None),
        ("ca125_missing_reason", Optional[MissingReasonEnum], None),
        ("cea_missing_reason", Optional[MissingReasonEnum], None),
        ("ca19_9_missing_reason", Optional[MissingReasonEnum], None),
        ("er_status", Optional[ErPrHpvStatusEnum], None),
        ("er_percent_positive_missing_reason", Optional[MissingReasonEnum], None),
        ("pr_status", Optional[ErPrHpvStatusEnum], None),
        ("pr_percent_positive_missing_reason", Optional[MissingReasonEnum], None),
        ("her2_ihc_status", Optional[Her2StatusEnum], None),
        ("her2_ish_status", Optional[Her2StatusEnum], None),
        ("hpv_ihc_status", Optional[ErPrHpvStatusEnum], None),
        ("hpv_pcr_status", Optional[ErPrHpvStatusEnum], None),
        ("hpv_strain", Optional[List[HpvStrainEnum]], None),
    ],
)

BaseComorbiditySchema = create_schema(
    Comorbidity,
    name="BaseComorbiditySchema",
    exclude=["uuid", "donor_uuid", "submitter_donor_id", "program_id"],
    custom_fields=[
        ("prior_malignancy", Optional[uBooleanNotAvailableEnum], None),
        ("laterality_of_prior_malignancy", Optional[MalignancyLateralityEnum], None),
        (
            "comorbidity_type_code",
            Optional[str],
            Field(None, pattern=COMORBIDITY_REGEX, max_length=64),
        ),
        ("age_at_comorbidity_diagnosis_missing_reason", Optional[MissingReasonEnum], None),
        ("comorbidity_treatment_status", Optional[uBooleanEnum], None),
        ("comorbidity_treatment", Optional[str], Field(None, max_length=255)),
    ],
)

BaseExposureSchema = create_schema(
    Exposure,
    name="BaseExposureSchema",
    exclude=["uuid", "donor_uuid", "submitter_donor_id", "program_id"],
    custom_fields=[
        ("tobacco_smoking_status", Optional[SmokingStatusEnum], None),
        ("tobacco_type", Optional[List[TobaccoTypeEnum]], None),
        ("pack_years_smoked_missing_reason", Optional[MissingReasonEnum], None),
    ],
)
