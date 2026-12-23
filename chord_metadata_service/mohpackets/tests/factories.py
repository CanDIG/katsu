import random
import uuid
import math
import re

import factory

import chord_metadata_service.mohpackets.permissible_values as PERM_VAL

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

"""
    This file contains factory classes for generating test data.

    These factories make it easy to create mock instances of various models
    with customizable attributes, which simplifies the process of setting up
    test data for unit and integration tests.

    Example Usage:
        # This will create a Program instance with the specified program_id.
        program = ProgramFactory(program_id='CUSTOM_PROGRAM')

        # This will create a Donor instance and a Program instance
        donor = DonorFactory()

    Note:
        These factories use the Factory Boy library (https://factoryboy.readthedocs.io/)
        to generate test data.
        Some business logic is not strictly enforced. For example,
        date_of_birth could have mismatched month_interval and day_interval.

    Author: Son Chau & Marion Shadbolt
"""


def days_to_months(day_interval):
    """Convert a day interval to a month interval."""
    if day_interval is not None:
        return int(math.floor(day_interval * 0.032855))
    return None


def day_interval_with_nulls():
    if random.random() < 0.1:
        return None
    return {"day_interval": random.randint(3650, 16425)}


class ProgramFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Program

    # default values
    program_id = factory.Sequence(lambda n: "PROGRAM_%d" % n)
    program_name = factory.Faker("sentence", nb_words=3)
    program_description = factory.Faker("paragraph")
    keywords = factory.List([factory.Faker("word") for _ in range(2)])
    status = factory.Faker("random_element", elements=PERM_VAL.STATUS)
    context = factory.Faker("random_element", elements=PERM_VAL.CONTEXT)
    participant_criteria = factory.Faker("sentence")
    principal_investigators = factory.List([factory.Faker("name")])
    lead_organizations = factory.List([factory.Faker("company")])
    collaborators = factory.List([factory.Faker("company")])
    funding_sources = factory.List([factory.Faker("company")])
    publication_links = factory.List(
        [factory.Faker("uri")]
    )
    program_url = factory.Faker("uri")
    pancan_cohort = factory.Faker("random_element", elements=PERM_VAL.PANCAN_COHORT)
    pancan_id = factory.Sequence(lambda n: "PANCAN_%d" % n)


class DonorFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Donor
        exclude = ("is_deceased_bool", "fill_dob", "date_of_death_is_null")

    # default values
    submitter_donor_id = factory.Sequence(lambda n: "DONOR_%d" % n)
    gender = factory.Faker("random_element", elements=PERM_VAL.GENDER)
    sex_at_birth = factory.Faker("random_element", elements=PERM_VAL.SEX_AT_BIRTH)
    is_deceased_bool = factory.Faker("pybool")
    is_deceased = factory.Maybe("is_deceased_bool",
                                "Yes",
                                factory.Faker("random_element", elements=["No", "Not available"]))
    lost_to_followup_reason = None
    lost_to_follow_up = factory.Maybe(
        "is_deceased_bool",
        yes_declaration=None,
        no_declaration=factory.Faker(
            "random_element", elements=["Yes", "No", "Not available"]
        ),
    )

    fill_dob = factory.Faker("pybool", truth_probability=80)
    date_of_birth = factory.Maybe(
        "fill_dob",
        yes_declaration=factory.LazyFunction(
            lambda: {
                "day_interval": random.randint(-21900, -12775),
            }
        ),
        no_declaration=None,
    )
    date_of_birth_missing_reason = factory.Maybe(
        "fill_dob",
        yes_declaration=None,
        no_declaration=factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    )

    date_of_death = factory.Maybe(
        "is_deceased_bool",
        yes_declaration=factory.LazyFunction(day_interval_with_nulls),
        no_declaration=None,
    )
    date_of_death_is_null = factory.LazyAttribute(lambda o: o.date_of_death is None and o.is_deceased_bool)
    date_of_death_missing_reason = factory.Maybe(
        "date_of_death_is_null",
        yes_declaration=factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON),
        no_declaration=None,
    )
    date_of_death_is_estimated = factory.Maybe(
        "is_deceased_bool",
        yes_declaration=factory.Faker("random_element", elements=PERM_VAL.UBOOLEAN),
        no_declaration=None,
    )
    date_resolution = "day"

    cause_of_death = factory.Maybe(
        "is_deceased_bool",
        yes_declaration=factory.Faker(
            "random_element", elements=PERM_VAL.CAUSE_OF_DEATH
        ),
        no_declaration="Not applicable",
    )

    # set foreign key
    program_id = factory.SubFactory(ProgramFactory)

    @factory.post_generation
    def consistent_dates(self, create, extracted, **kwargs):
        "Calculate a month interval after the object is created so that the day and month intervals are consistent."
        if self.date_of_birth:
            try:
                self.date_of_birth["month_interval"] = days_to_months(
                    self.date_of_birth["day_interval"]
                )
            except KeyError:
                self.date_of_birth = {"day_interval": random.randint(-21900, -18220)}
                self.date_of_birth["month_interval"] = days_to_months(
                    self.date_of_birth["day_interval"]
                )
        if self.date_of_death:
            self.date_of_death["month_interval"] = days_to_months(
                self.date_of_death["day_interval"]
            )

    @factory.post_generation
    def set_lost_to_followup_reason(self, create, extracted, **kwargs):
        "Provide a reason only when the donor was lost to follow-up."
        if self.lost_to_follow_up == "Yes":
            self.lost_to_followup_reason = random.choice(
                PERM_VAL.LOST_TO_FOLLOWUP_REASON
            )
            if create:
                self.save()


class PrimaryDiagnosisFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = PrimaryDiagnosis

    # Default values
    submitter_primary_diagnosis_id = factory.Sequence(lambda n: "DIAG_%d" % n)
    date_of_diagnosis = None
    date_of_diagnosis_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    cancer_type_code = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    basis_of_diagnosis = factory.Faker(
        "random_element", elements=PERM_VAL.BASIS_OF_DIAGNOSIS
    )
    laterality = factory.Faker(
        "random_element", elements=PERM_VAL.PRIMARY_DIAGNOSIS_LATERALITY
    )
    clinical_tumour_staging_system = factory.Faker(
        "random_element", elements=PERM_VAL.TUMOUR_STAGING_SYSTEM
    )
    clinical_t_category = factory.Faker("random_element", elements=PERM_VAL.T_CATEGORY)
    clinical_n_category = factory.Faker("random_element", elements=PERM_VAL.N_CATEGORY)
    clinical_m_category = factory.Faker("random_element", elements=PERM_VAL.M_CATEGORY)
    clinical_stage_group = factory.Faker(
        "random_element", elements=PERM_VAL.STAGE_GROUP
    )
    primary_site = factory.Faker(
        "random_element",
        elements=PERM_VAL.PRIMARY_SITE,
    )
    pathological_tumour_staging_system = factory.Faker(
        "random_element", elements=PERM_VAL.TUMOUR_STAGING_SYSTEM
    )
    pathological_t_category = factory.Faker(
        "random_element", elements=PERM_VAL.T_CATEGORY
    )
    pathological_n_category = factory.Faker(
        "random_element", elements=PERM_VAL.N_CATEGORY
    )
    pathological_m_category = factory.Faker(
        "random_element", elements=PERM_VAL.M_CATEGORY
    )
    pathological_stage_group = factory.Faker(
        "random_element", elements=PERM_VAL.STAGE_GROUP
    )

    # Set the foreign keys
    program_id = factory.SelfAttribute("donor_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("donor_uuid.submitter_donor_id")
    donor_uuid = factory.SubFactory(DonorFactory)


    @factory.post_generation
    def set_date(self, create, extracted, **kwargs):
        if random.random() < 0.15:
            self.date_of_diagnosis = None
        else:
            self.date_of_diagnosis = {"month_interval": 0, "day_interval": 0}
            self.date_of_diagnosis_missing_reason = None


class SpecimenFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Specimen

    # default values
    submitter_specimen_id = factory.Sequence(lambda n: "SPECIMEN_%d" % n)

    specimen_collection_date = None
    specimen_collection_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    specimen_storage = factory.Faker("random_element", elements=PERM_VAL.STORAGE)
    specimen_processing = factory.Faker(
        "random_element", elements=PERM_VAL.SPECIMEN_PROCESSING
    )
    tumour_histological_type = None
    specimen_anatomic_location = factory.Faker(
        "random_element",
        elements=[
            "C00.6",
            "C00.8",
            "C01.9",
            "C02.0",
            "C02.1",
            "C02.2",
            "C02.3",
            "C02.4",
            "C02.8",
            "C02.9",
            "C03.0",
            "C03.1",
        ],
    )
    specimen_laterality = factory.Faker(
        "random_element", elements=PERM_VAL.SPECIMEN_LATERALITY
    )
    reference_pathology_confirmed_diagnosis = factory.Faker(
        "random_element", elements=PERM_VAL.CONFIRMED_DIAGNOSIS_TUMOUR
    )
    reference_pathology_confirmed_tumour_presence = factory.Faker(
        "random_element", elements=PERM_VAL.CONFIRMED_DIAGNOSIS_TUMOUR
    )
    tumour_grading_system = factory.Faker(
        "random_element", elements=PERM_VAL.TUMOUR_GRADING_SYSTEM
    )
    tumour_grade = factory.Faker("random_element", elements=PERM_VAL.TUMOUR_GRADE)
    percent_tumour_cells_range = factory.Faker(
        "random_element", elements=PERM_VAL.PERCENT_CELLS_RANGE
    )
    percent_tumour_cells_measurement_method = factory.Faker(
        "random_element", elements=PERM_VAL.CELLS_MEASURE_METHOD
    )
    specimen_tissue_source = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)

    tumour_normal_designation = factory.Iterator(PERM_VAL.TUMOUR_DESIGNATION)
    specimen_type = factory.Faker("random_element", elements=PERM_VAL.SPECIMEN_TYPE)

    # set foreign keys
    program_id = factory.SelfAttribute("primary_diagnosis_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute(
        "primary_diagnosis_uuid.submitter_donor_id"
    )
    donor_uuid = factory.SelfAttribute("primary_diagnosis_uuid.donor_uuid")
    submitter_primary_diagnosis_id = factory.SelfAttribute(
        "primary_diagnosis_uuid.submitter_primary_diagnosis_id"
    )
    primary_diagnosis_uuid = factory.SubFactory(PrimaryDiagnosisFactory)
    submitter_treatment_id = None

    @factory.post_generation
    def set_status(self, create, extracted, **kwargs):
        if random.random() > 0.15:
            self.specimen_tissue_source = random.choice(PERM_VAL.SPECIMEN_TISSUE_SOURCE)

    @factory.post_generation
    def set_date(self, create, extracted, **kwargs):
        """85% of the time, set a specimen collection date."""
        if random.random() < 0.15:
            self.specimen_collection_date = None
        else:
            self.specimen_collection_date = {"day_interval": random.randint(0, 90)}
            self.specimen_collection_date["month_interval"] = days_to_months(
                self.specimen_collection_date["day_interval"]
            )
            self.specimen_collection_date_missing_reason = None

    @factory.post_generation
    def set_months(self, create, extracted, **kwargs):
        if self.specimen_collection_date:
            self.specimen_collection_date["month_interval"] = days_to_months(
                self.specimen_collection_date["day_interval"]
            )

    @factory.post_generation
    def generate_histology_code(self, create, extracted, **kwargs):
        one = str(random.randint(8, 9))
        two = str(random.randint(0, 999)).rjust(3, "0")
        code = one + two + "/3"
        self.tumour_histological_type = code


class SampleRegistrationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SampleRegistration

    # default values
    submitter_sample_id = factory.Sequence(lambda n: "SAMPLE_%d" % n)
    sample_type = factory.Faker("random_element", elements=PERM_VAL.SAMPLE_TYPE)

    # set foreign keys
    program_id = factory.SelfAttribute("specimen_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("specimen_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("specimen_uuid.donor_uuid")
    submitter_specimen_id = factory.SelfAttribute("specimen_uuid.submitter_specimen_id")
    specimen_uuid = factory.SubFactory(SpecimenFactory)


class TreatmentFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Treatment

    # default values
    submitter_treatment_id = factory.Sequence(lambda n: "TREATMENT_%d" % n)
    treatment_type = factory.Faker(
        "random_elements",
        elements=PERM_VAL.TREATMENT_TYPE,
        length=random.randint(1, 5),
        unique=True,
    )
    is_primary_treatment = factory.Faker("random_element", elements=["Yes", "No"])
    treatment_start_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    treatment_end_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)

    treatment_intent = factory.Faker(
        "random_element", elements=PERM_VAL.TREATMENT_INTENT
    )
    treatment_setting = factory.Faker(
        "random_element", elements=PERM_VAL.TREATMENT_SETTING
    )
    response_to_treatment_criteria_method = factory.Faker(
        "random_element", elements=PERM_VAL.TREATMENT_RESPONSE_METHOD
    )
    response_to_treatment = factory.Faker(
        "random_element", elements=PERM_VAL.TREATMENT_RESPONSE
    )
    status_of_treatment = factory.Faker(
        "random_element", elements=PERM_VAL.TREATMENT_STATUS
    )

    # set foreign keys
    program_id = factory.SelfAttribute("primary_diagnosis_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute(
        "primary_diagnosis_uuid.submitter_donor_id"
    )
    donor_uuid = factory.SelfAttribute("primary_diagnosis_uuid.donor_uuid")
    submitter_primary_diagnosis_id = factory.SelfAttribute(
        "primary_diagnosis_uuid.submitter_primary_diagnosis_id"
    )
    primary_diagnosis_uuid = factory.SubFactory(PrimaryDiagnosisFactory)

    @factory.post_generation
    def set_treatment_dates(self, create, extracted, **kwargs):
        if random.random() < 0.15:
            self.treatment_start_date = None
        else:
            day_int = random.randint(5, 180)
            self.treatment_start_date = {
                "day_interval": day_int,
                "month_interval": days_to_months(day_int),
            }
            self.treatment_start_date_missing_reason = None
        if random.random() < 0.15:
            self.treatment_end_date = None
        else:
            if self.status_of_treatment != "Treatment ongoing":
                if self.treatment_start_date:
                    min_start = self.treatment_start_date["day_interval"] + 30
                else:
                    min_start = 5
                min_end = min_start + 365
                day_int = random.randint(min_start, min_end)
                self.treatment_end_date = {
                    "day_interval": day_int,
                    "month_interval": days_to_months(day_int),
                }
                self.treatment_end_date_missing_reason = None
            else:
                self.treatment_end_date_missing_reason = "Not applicable"

    @factory.post_generation
    def correct_treatment_type(self, create, extracted, **kwargs):
        if self.treatment_type and "No treatment" in self.treatment_type:
            self.treatment_type = ["No treatment"]
        self.treatment_type = [x for x in self.treatment_type if x is not None]


class SystemicTherapyFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SystemicTherapy

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    systemic_therapy_type = factory.Faker(
        "random_element", elements=PERM_VAL.SYSTEMIC_THERAPY_TYPE
    )
    days_per_cycle = None
    days_per_cycle_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    number_of_cycles = None
    number_of_cycles_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    start_date = None
    start_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    end_date = None
    end_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    drug_reference_database = factory.Faker(
        "random_element", elements=PERM_VAL.DRUG_REFERENCE_DB
    )
    drug_name = factory.Faker("pystr", min_chars=10, max_chars=30)
    drug_reference_identifier = factory.Faker("pystr", min_chars=10, max_chars=30)
    drug_dose_units = factory.Faker("random_element", elements=PERM_VAL.DOSAGE_UNITS)
    prescribed_cumulative_drug_dose = None
    prescribed_cumulative_drug_dose_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    actual_cumulative_drug_dose = None
    actual_cumulative_drug_dose_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)

    # set foreign keys
    program_id = factory.SelfAttribute("treatment_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("treatment_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("treatment_uuid.donor_uuid")
    submitter_treatment_id = factory.SelfAttribute(
        "treatment_uuid.submitter_treatment_id"
    )
    treatment_uuid = factory.SubFactory(TreatmentFactory)


    @factory.post_generation
    def set_levels(self, create, extracted, **kwargs):
        # set the levels for 90% of the generated fields
        if random.randint(1,10) > 1:
            self.days_per_cycle_missing_reason = None
            self.days_per_cycle = random.randint(1,30)
        if random.randint(1,10) > 1:
            self.number_of_cycles_missing_reason = None
            self.number_of_cycles = random.randint(1,10)
        if random.randint(1,10) > 1:
            self.prescribed_cumulative_drug_dose_missing_reason = None
            self.prescribed_cumulative_drug_dose = round(random.uniform(20,50), 2)
        if random.randint(1,10) > 1:
            self.actual_cumulative_drug_dose_missing_reason = None
            self.actual_cumulative_drug_dose = round(random.uniform(51,100), 2)


    @factory.post_generation
    def add_dates(self, create, extracted, **kwargs):
        # for 15%, leave as is (that is, no start date)
        if random.random() < 0.15:
            pass
        else:
            treatment = self.treatment_uuid
            if treatment.treatment_start_date and treatment.treatment_end_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                self.start_date = {
                    "day_interval": random.randint(
                        treatment.treatment_start_date["day_interval"],
                        treatment.treatment_end_date["day_interval"],
                    )
                }
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                self.end_date = {
                    "day_interval": random.randint(
                        self.start_date["day_interval"],
                        treatment.treatment_end_date["day_interval"],
                    )
                }
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )
            elif treatment.treatment_start_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                self.start_date = {
                    "day_interval": random.randint(
                        treatment.treatment_start_date["day_interval"],
                        treatment.treatment_start_date["day_interval"] + 100,
                    )
                }
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                self.end_date = {
                    "day_interval": random.randint(
                        self.start_date["day_interval"],
                        self.start_date["day_interval"] + 100,
                    )
                }
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )
            elif treatment.treatment_end_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                day_int = random.randint(
                    max([0, (treatment.treatment_end_date["day_interval"] - 100)]),
                    treatment.treatment_end_date["day_interval"],
                )
                self.start_date = {"day_interval": day_int}
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                day_int = random.randint(
                    self.start_date["day_interval"],
                    treatment.treatment_end_date["day_interval"],
                )
                self.end_date = {"day_interval": day_int}
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )

    @factory.post_generation
    def add_systemic_therapy_treatment_type(self, create, extracted, **kwargs):
        treatment = self.treatment_uuid
        if treatment.treatment_type == [None] or treatment.treatment_type is None:
            treatment.treatment_type = ["Systemic therapy"]
        elif "Systemic therapy" not in treatment.treatment_type:
            treatment.treatment_type.append("Systemic therapy")
        if "No treatment" in treatment.treatment_type:
            treatment.treatment_type.remove("No treatment")
        treatment.treatment_type = [
            x for x in treatment.treatment_type if x is not None
        ]


class RadiopharmaceuticalTherapyFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = RadiopharmaceuticalTherapy

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    rxnorm_code = factory.Faker("pystr", min_chars=4, max_chars=8)
    agent_name = factory.Faker("pystr", min_chars=10, max_chars=30)
    radionuclide = factory.Faker("random_element", elements=PERM_VAL.RADIONUCLIDE)
    radionuclide_other = None
    start_date = None
    start_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    end_date = None
    end_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    drug_dose_units = factory.Faker("random_element", elements=PERM_VAL.DRUG_DOSE_UNITS)
    mass_unit_ucum = factory.Faker("random_element", elements=PERM_VAL.MASS_UNIT_UCUM)

    # set foreign keys
    program_id = factory.SelfAttribute("treatment_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("treatment_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("treatment_uuid.donor_uuid")
    submitter_treatment_id = factory.SelfAttribute(
        "treatment_uuid.submitter_treatment_id"
    )
    treatment_uuid = factory.SubFactory(TreatmentFactory)

    cumulative_drug_dose = None
    cumulative_drug_dose_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    mass_value = None
    mass_value_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    number_of_cycles = None
    number_of_cycles_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)


    @factory.post_generation
    def set_levels(self, create, extracted, **kwargs):
        # set the levels for 90% of the generated fields
        if random.randint(1,10) > 1:
            self.cumulative_drug_dose_missing_reason = None
            self.cumulative_drug_dose = round(random.uniform(1,500), 1)
        if random.randint(1,10) > 1:
            self.mass_value_missing_reason = None
            self.mass_value = round(random.uniform(1,100), 1)
        if random.randint(1,10) > 1:
            self.number_of_cycles_missing_reason = None
            self.number_of_cycles = random.randint(1,10)

    @factory.post_generation
    def add_dates(self, create, extracted, **kwargs):
        if random.randint(1,10) > 1:
            treatment = self.treatment_uuid
            if treatment.treatment_start_date and treatment.treatment_end_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                self.start_date = {
                    "day_interval": random.randint(
                        treatment.treatment_start_date["day_interval"],
                        treatment.treatment_end_date["day_interval"],
                    )
                }
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                self.end_date = {
                    "day_interval": random.randint(
                        self.start_date["day_interval"],
                        treatment.treatment_end_date["day_interval"],
                    )
                }
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )
            elif treatment.treatment_start_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                self.start_date = {
                    "day_interval": random.randint(
                        treatment.treatment_start_date["day_interval"],
                        treatment.treatment_start_date["day_interval"] + 100,
                    )
                }
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                self.end_date = {
                    "day_interval": random.randint(
                        self.start_date["day_interval"],
                        self.start_date["day_interval"] + 100,
                    )
                }
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )
            elif treatment.treatment_end_date:
                self.start_date_missing_reason = None
                self.end_date_missing_reason = None
                day_int = random.randint(
                    max([0, (treatment.treatment_end_date["day_interval"] - 100)]),
                    treatment.treatment_end_date["day_interval"],
                )
                self.start_date = {"day_interval": day_int}
                self.start_date["month_interval"] = days_to_months(
                    self.start_date["day_interval"]
                )
                day_int = random.randint(
                    self.start_date["day_interval"],
                    treatment.treatment_end_date["day_interval"],
                )
                self.end_date = {"day_interval": day_int}
                self.end_date["month_interval"] = days_to_months(
                    self.end_date["day_interval"]
                )
            else:
                self.end_date = None
                self.end_date_missing_reason = "Not applicable"

    @factory.post_generation
    def add_radiopharmaceutical_treatment_type(self, create, extracted, **kwargs):
        treatment = self.treatment_uuid
        if treatment.treatment_type == [None] or treatment.treatment_type is None:
            treatment.treatment_type = ["Radiopharmaceutical Therapy"]
        elif "Radiopharmaceutical Therapy" not in treatment.treatment_type:
            treatment.treatment_type.append("Radiopharmaceutical Therapy")
        if "No treatment" in treatment.treatment_type:
            treatment.treatment_type.remove("No treatment")
        treatment.treatment_type = [
            x for x in treatment.treatment_type if x is not None
        ]


class RadiationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Radiation

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    radiation_therapy_modality = factory.Faker(
        "random_element", elements=PERM_VAL.RADIATION_THERAPY_MODALITY
    )
    radiation_therapy_type = factory.Faker(
        "random_element", elements=PERM_VAL.THERAPY_TYPE
    )
    anatomical_site_irradiated = factory.Faker(
        "random_element", elements=PERM_VAL.RADIATION_ANATOMICAL_SITE
    )
    radiation_boost = factory.Faker("random_element", elements=PERM_VAL.UBOOLEAN)
    reference_radiation_treatment_id = factory.Faker("word")

    # set foreign keys
    program_id = factory.SelfAttribute("treatment_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("treatment_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("treatment_uuid.donor_uuid")
    submitter_treatment_id = factory.SelfAttribute(
        "treatment_uuid.submitter_treatment_id"
    )
    treatment_uuid = factory.SubFactory(TreatmentFactory)
    radiation_therapy_fractions = None
    radiation_therapy_fractions_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    radiation_therapy_dosage = None
    radiation_therapy_dosage_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)


    @factory.post_generation
    def set_levels(self, create, extracted, **kwargs):
        # set the levels for 90% of the generated fields
        if random.randint(1,10) > 1:
            self.radiation_therapy_fractions_missing_reason = None
            self.radiation_therapy_fractions = random.randint(1,30)
        if random.randint(1,10) > 1:
            self.radiation_therapy_dosage_missing_reason = None
            self.radiation_therapy_dosage = random.randint(1,100)

    @factory.post_generation
    def add_radiation_treatment_type(self, create, extracted, **kwargs):
        treatment = self.treatment_uuid
        if not treatment.treatment_type:
            treatment.treatment_type = []
        if treatment.treatment_type:
            if "Radiation therapy" not in treatment.treatment_type:
                treatment.treatment_type.append("Radiation therapy")
            if "No treatment" in treatment.treatment_type:
                treatment.treatment_type.remove("No treatment")
        treatment.treatment_type = [
            x for x in treatment.treatment_type if x is not None
        ]


class SurgeryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Surgery

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    surgery_type = factory.Faker("pystr", min_chars=10, max_chars=64)
    surgery_site = factory.Faker(
        "random_element",
        elements=[
            "C00.0",
            "C00.1",
            "C00.2",
            "C00.3",
            "C00.4",
            "C00.5",
            "C00.6",
            "C02.3",
            "C02.4",
            "C02.8",
            "C02.9",
            "C03.0",
            "C03.1",
        ],
    )
    surgery_location = factory.Faker(
        "random_element", elements=PERM_VAL.SURGERY_LOCATION
    )
    tumour_focality = factory.Faker("random_element", elements=PERM_VAL.TUMOUR_FOCALITY)
    residual_tumour_classification = factory.Faker(
        "random_element", elements=PERM_VAL.TUMOUR_CLASSIFICATION
    )
    margins_status = factory.Faker(
        "random_element", elements=PERM_VAL.MARGINS_STATUS
    )
    lymphovascular_invasion = factory.Faker(
        "random_element", elements=PERM_VAL.LYMPHOVASCULAR_INVASION
    )
    perineural_invasion = factory.Faker(
        "random_element", elements=PERM_VAL.PERINEURAL_INVASION
    )
    surgery_reference_database = factory.Faker(
        "random_element", elements=PERM_VAL.SURGERY_REFERENCE_DATABASE
    )
    surgery_reference_identifier = None

    # set foreign keys
    program_id = factory.SelfAttribute("treatment_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("treatment_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("treatment_uuid.donor_uuid")
    submitter_treatment_id = factory.SelfAttribute(
        "treatment_uuid.submitter_treatment_id"
    )
    treatment_uuid = factory.SubFactory(TreatmentFactory)

    tumour_length = None
    tumour_length_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    tumour_width = None
    tumour_width_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    greatest_dimension_tumour = None
    greatest_dimension_tumour_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)


    @factory.post_generation
    def set_levels(self, create, extracted, **kwargs):
        # set the levels for 90% of the generated fields
        if random.randint(1,10) > 1:
            self.tumour_length_missing_reason = None
            self.tumour_length = random.randint(1,10)
        if random.randint(1,10) > 1:
            self.tumour_width_missing_reason = None
            self.tumour_width = random.randint(1,10)
        if random.randint(1,10) > 1:
            self.greatest_dimension_tumour_missing_reason = None
            self.greatest_dimension_tumour = random.randint(1,10)

    @factory.post_generation
    def add_surgery_treatment_type(self, create, extracted, **kwargs):
        treatment = self.treatment_uuid
        if not treatment.treatment_type:
            treatment.treatment_type = []
        if "Surgery" not in treatment.treatment_type:
            treatment.treatment_type.append("Surgery")
        if "No treatment" in treatment.treatment_type:
            treatment.treatment_type.remove("No treatment")
        treatment.treatment_type = [
            x for x in treatment.treatment_type if x is not None
        ]


class FollowUpFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = FollowUp

    # default values
    submitter_follow_up_id = factory.Sequence(lambda n: "FOLLOW_UP_%d" % n)
    date_of_followup = None
    date_of_followup_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    disease_status_at_followup = factory.Faker(
        "random_element", elements=PERM_VAL.DISEASE_STATUS_FOLLOWUP
    )
    relapse_type = factory.Faker("random_element", elements=PERM_VAL.RELAPSE_TYPE)
    date_of_relapse = None
    date_of_relapse_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    method_of_progression_status = factory.Faker(
        "random_elements",
        elements=PERM_VAL.PROGRESSION_STATUS_METHOD,
        length=random.randint(1, 5),
        unique=True,
    )
    anatomic_site_progression_or_recurrence = None

    # set foreign keys
    program_id = factory.SelfAttribute("treatment_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("treatment_uuid.submitter_donor_id")
    donor_uuid = factory.SelfAttribute("treatment_uuid.donor_uuid")
    submitter_primary_diagnosis_id = factory.SelfAttribute(
        "treatment_uuid.submitter_primary_diagnosis_id"
    )
    primary_diagnosis_uuid = factory.SelfAttribute(
        "treatment_uuid.primary_diagnosis_uuid"
    )
    submitter_treatment_id = factory.SelfAttribute(
        "treatment_uuid.submitter_treatment_id"
    )
    treatment_uuid = factory.SubFactory(TreatmentFactory)


    @factory.post_generation
    def set_date(self, create, extracted, **kwargs):
        if random.random() < 0.15:
            self.date_of_followup = None
        else:
            self.date_of_followup = {"month_interval": 0, "day_interval": 0}
            self.date_of_followup_missing_reason = None
        if random.random() < 0.15:
            self.date_of_relapse = None
        else:
            self.date_of_relapse = {"month_interval": 0, "day_interval": 0}
            self.date_of_relapse_missing_reason = None


    @factory.post_generation
    def clean_nulls_method(self, create, extracted, **kwargs):
        if self.method_of_progression_status:
            self.method_of_progression_status = [
                x for x in self.method_of_progression_status if x is not None
            ]


class BiomarkerFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Biomarker

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    test_date = factory.LazyFunction(
        lambda: {
            "month_interval": random.randint(0, 1000),
            "day_interval": random.randint(0, 3000),
        }
    )
    test_date_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    er_status = factory.Faker("random_element", elements=PERM_VAL.ER_PR_HPV_STATUS)
    er_percent_positive = factory.Faker(
        "pyfloat", positive=True, left_digits=2, right_digits=1
    )
    pr_status = factory.Faker("random_element", elements=PERM_VAL.ER_PR_HPV_STATUS)
    pr_percent_positive = factory.Faker(
        "pyfloat", positive=True, left_digits=2, right_digits=1
    )
    her2_ihc_status = factory.Faker("random_element", elements=PERM_VAL.HER2_STATUS)
    her2_ish_status = factory.Faker("random_element", elements=PERM_VAL.HER2_STATUS)
    hpv_ihc_status = factory.Faker("random_element", elements=PERM_VAL.ER_PR_HPV_STATUS)
    hpv_pcr_status = factory.Faker("random_element", elements=PERM_VAL.ER_PR_HPV_STATUS)
    hpv_strain = factory.Faker(
        "random_elements",
        elements=PERM_VAL.HPV_STRAIN,
        length=random.randint(1, 5),
        unique=True,
    )
    submitter_specimen_id = None
    submitter_primary_diagnosis_id = None
    submitter_treatment_id = None
    submitter_follow_up_id = None

    # set foreign keys
    program_id = factory.SelfAttribute("donor_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("donor_uuid.submitter_donor_id")
    donor_uuid = factory.SubFactory(DonorFactory)

    psa_level = None
    psa_level_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    ca125 = None
    ca125_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    cea = None
    cea_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)
    ca19_9 = None
    ca19_9_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)

    @factory.post_generation
    def set_levels(self, create, extracted, **kwargs):
        # set the levels for 90% of the generated fields
        if random.randint(1,10) > 1:
            self.psa_level_missing_reason = None
            self.psa_level = round(random.random() * 100, 2)
        if random.randint(1,10) > 1:
            self.ca125_missing_reason = None
            self.ca125 = round(random.random() * 100, 2)
        if random.randint(1,10) > 1:
            self.cea_missing_reason = None
            self.cea = round(random.random() * 100, 2)
        if random.randint(1,10) > 1 :
            self.ca19_9 = round(random.random() * 100, 2)
            self.ca19_9_missing_reason = None

    @factory.post_generation
    def set_date(self, create, extracted, **kwargs):
        """Set dates after object generation to ensure consistency with death and birth dates of the donor.
        Date generated will not necessarily be consistent with other linked objects if linked to a diagnosis, treatment,
        followup or specimen.
        """
        donor = self.donor_uuid
        if random.randint(1,10) > 1:
            self.test_date_missing_reason = None
            if donor.date_of_death and donor.date_of_birth:
                if donor.date_of_death["day_interval"] is None:
                    test_day_int = random.randint(
                        donor.date_of_birth["day_interval"], donor.date_of_birth["day_interval"] + 500
                    )
                else:
                    test_day_int = random.randint(
                        donor.date_of_birth["day_interval"], donor.date_of_death["day_interval"]
                    )
                test_month_int = days_to_months(test_day_int)
                self.test_date = {
                    "day_interval": test_day_int,
                    "month_interval": test_month_int,
                }
            elif donor.date_of_birth:
                test_day_int = random.randint(donor.date_of_birth["day_interval"], 32850)
                test_month_int = days_to_months(test_day_int)
                self.test_date = {
                    "day_interval": test_day_int,
                    "month_interval": test_month_int,
                }
            else:
                test_day_int = random.randint(7500, 32850)
                test_month_int = days_to_months(test_day_int)
                self.test_date = {
                    "day_interval": test_day_int,
                    "month_interval": test_month_int,
                }
        else:
            self.test_date = None

    # @factory.post_generation
    # def set_linkage(self, create, extracted, **kwargs):
    #     linked_event = random.choice(['specimen', 'primary_diagnosis', 'treatment', None])
    #     biomarker = self
    #     # if biomarker.submitter_treatment_id:
    #     #     treatment = biomarker.submitter_treatment_id
    #     #     biomarker.submitter_treatment_id = treatment.submitter_treatment_id
    #     # if biomarker.submitter_primary_diagnosis_id:
    #     #     pd = biomarker.submitter_primary_diagnosis_id
    #     #     biomarker.submitter_primary_diagnosis_id = pd.submitter_treatment_id
    #     if linked_event == "specimen":
    #         specimen = self.specimen_uuid
    #         biomarker.submitter_specimen_id = specimen.submitter_specimen_id
    #     biomarker.save()


class ComorbidityFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Comorbidity

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    prior_malignancy = factory.Faker("random_element", elements=PERM_VAL.UBOOLEAN_NOT_AVAILABLE)
    laterality_of_prior_malignancy = factory.Faker(
        "random_element", elements=PERM_VAL.MALIGNANCY_LATERALITY
    )
    comorbidity_type_code = "Not available"
    comorbidity_treatment_status = factory.Faker(
        "random_element", elements=PERM_VAL.UBOOLEAN_NOT_AVAILABLE
    )
    comorbidity_treatment = factory.Faker("word")

    age_at_comorbidity_diagnosis = None
    age_at_comorbidity_diagnosis_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)

    # set foreign keys
    program_id = factory.SelfAttribute("donor_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("donor_uuid.submitter_donor_id")
    donor_uuid = factory.SubFactory(DonorFactory)


    @factory.post_generation
    def set_priors(self, create, extracted, **kwargs):
        comorbidity = self
        donor = self.donor_uuid
        cancer_treatments = [
            "Chemotherapy",
            "Hormone therapy",
            "Immunotherapy",
            "Radiation",
        ]

        # 90% are not missing_reason
        if random.randint(1,10) > 1:
            self.age_at_comorbidity_diagnosis_missing_reason = None

        if donor.date_of_birth:
            age_at_diagnosis = math.floor(donor.date_of_birth["month_interval"] / -12)
        type_match = None
        if comorbidity.comorbidity_type_code is not None:
            type_match = re.match(r"^[A-Z][0-9]{2}(\.[0-9]{1,3}[A-Z]?)?$", comorbidity.comorbidity_type_code)
        if type_match is not None:
            comorbidity.laterality_of_prior_malignancy = random.choice(
                PERM_VAL.MALIGNANCY_LATERALITY
            )
            if donor.date_of_birth:
                if comorbidity.age_at_comorbidity_diagnosis_missing_reason is None:
                    comorbidity.age_at_comorbidity_diagnosis = random.randint(
                        10, age_at_diagnosis
                    )
            comorbidity.prior_malignancy = "Yes"
            comorbidity.comorbidity_treatment_status = random.choice(PERM_VAL.UBOOLEAN)
            if comorbidity.comorbidity_treatment_status == "Yes":
                comorbidity.comorbidity_treatment = random.choice(cancer_treatments)
        elif comorbidity.comorbidity_type_code:
            comorbidity.comorbidity_treatment_status = random.choice(PERM_VAL.UBOOLEAN)
            if donor.date_of_birth:
                if comorbidity.age_at_comorbidity_diagnosis_missing_reason is None:
                    comorbidity.age_at_comorbidity_diagnosis = random.randint(
                        10, age_at_diagnosis
                    )


class ExposureFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Exposure
        exclude = ("tobacco_types")

    # default values
    uuid = factory.LazyFunction(uuid.uuid4)
    tobacco_smoking_status = factory.Faker(
        "random_element", elements=PERM_VAL.SMOKING_STATUS
    )
    tobacco_type = factory.Faker("random_elements", elements=PERM_VAL.TOBACCO_TYPE)
    pack_years_smoked = factory.Faker(
        "pyfloat",
        left_digits=2,
        right_digits=1,
        positive=True,
        min_value=1,
        max_value=100,
    )

    # set foreign keys
    program_id = factory.SelfAttribute("donor_uuid.program_id")
    submitter_donor_id = factory.SelfAttribute("donor_uuid.submitter_donor_id")
    donor_uuid = factory.SubFactory(DonorFactory)

    pack_years_smoked = None
    pack_years_smoked_missing_reason = factory.Faker("random_element", elements=PERM_VAL.MISSING_REASON)


    @factory.post_generation
    def set_smoking_information(self, create, extracted, **kwargs):
        if self.tobacco_smoking_status:
            if self.tobacco_smoking_status not in [
                "Not applicable",
                "Not available",
                "Lifelong non-smoker (<100 cigarettes smoked in lifetime)",
            ]:
                tobacco_types = list(PERM_VAL.TOBACCO_TYPE)
                tobacco_types.remove("Not applicable")
                self.tobacco_type = random.sample(
                    tobacco_types, k=random.randint(1, 3)
                )
                if len(self.tobacco_type) > 1 and "Unknown" in self.tobacco_type:
                    self.tobacco_type.remove("Unknown")
                if (
                    self.tobacco_smoking_status
                    == "Current reformed smoker, duration not specified"
                ):
                    self.pack_years_smoked = None
                else:
                    # 90% not missing_reason
                    if random.randint(1,10) > 1:
                        self.pack_years_smoked_missing_reason = None
                        self.pack_years_smoked = random.uniform(5.0, 70.0)
            else:
                self.pack_years_smoked = None
                self.pack_years_smoked_missing_reason = None
        else:
            self.pack_years_smoked = None
            self.pack_years_smoked_missing_reason = None
