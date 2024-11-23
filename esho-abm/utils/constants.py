BASE_BANK_EQUITY = 100000000
BASE_BANK_MIN_RESERVES_RATIO = 0.03
BASE_BANK_CAPITAL_RATIO = 0.08
BANK_RISK_WEIGHTED_ASSETS_MULTIPLIER = 0.5



DEPOSITOR_INITIAL_DEPOSIT = 1000000

DEPOSITOR_INCOME_DICT = {
    'admin.': 1938,
    'blue-collar': 1092,
    'entrepreneur': 1509,
    'housemaid': 1022,
    'management': 2061,
    'retired': 1662,
    'self-employed': 1787,
    'services': 1588,
    'student': 1080,
    'technician': 1373,
    'unemployed': 1063,
    'unknown': 1475,
}


DEPOSITOR_FINANCIAL_LITERACY_FEMALE_FACTOR = 0.95
DEPOSITOR_FINANCIAL_LITERACY_MALE_FACTOR = 1.00

DEPOSITOR_FINANCIAL_ADVISORY_USE_FEMALE_FACTOR = 0.02
DEPOSITOR_FINANCIAL_ADVISORY_USE_MALE_FACTOR = 0.00

DEPOSITOR_FINANCIAL_LITERACY_AGE_WEIGHT = 0.3
DEPOSITOR_FINANCIAL_LITERACY_GENDER_WEIGHT = 0.2
DEPOSITOR_FINANCIAL_LITERACY_INCOME_WEIGHT = 0.3
DEPOSITOR_FINANCIAL_LITERACY_EDUCATION_WEIGHT = 0.2

DEPOSITOR_FINANCIAL_ADVISORY_USE_AGE_WEIGHT = 0.4
DEPOSITOR_FINANCIAL_ADVISORY_USE_INCOME_WEIGHT = 0.3
DEPOSITOR_FINANCIAL_ADVISORY_USE_EDUCATION_WEIGHT = 0.3

INTEREST_RATE_REGIME_MEAN_1 = 0.05
INTEREST_RATE_REGIME_MEAN_2 = 0.1

MFT_DEFINITION = {
    'CONSERVATIVE_SAVER': {
        'mft_deposit_level': 1000000,
        'mft_interest_rate': 0.03,
        'mft_withdrawal_rate': 0.02,
        'mft_agg_deposit_level': 1000000
    },
    'RATE_CHASER': {
        'mft_deposit_level': 2000000,
        'mft_interest_rate': 0.05,
        'mft_withdrawal_rate': 0.03,
        'mft_agg_deposit_level': 1000000
    },
    'CASUAL_DEPOSITOR': {
        'mft_deposit_level': 500000,
        'mft_interest_rate': 0.02,
        'mft_withdrawal_rate': 0.01,
        'mft_agg_deposit_level': 1000000
    }
    }