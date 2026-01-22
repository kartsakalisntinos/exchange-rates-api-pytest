import pytest
from src.api.exchange_rates import get_latest_rates
from src.api.historical_rates import get_historical_rates
from src.api.pair_conversion import convert_pair
from src.api.supported_codes import get_supported_codes
from src.models.historical.error import HistoricalRatesErrorResponse
from src.models.historical.success import HistoricalRatesSuccess
from src.models.latest_rates.success import LatestRatesSuccess
from src.logger import get_logger
import json

from src.models.pair.success import PairConversionSuccess
from src.models.supported_codes.success import SupportedCodesSuccess

logger = get_logger(__name__)


@pytest.mark.parametrize(
    "base_currency",
    ["USD", "EUR", "GBP"],
)
@pytest.mark.smoke
def test_verify_latest_rates_success(base_currency):
    # Arrange
    logger.info(f"Testing latest exchange rates for base currency: {base_currency}")

    # Act
    status_code, response_json = get_latest_rates(base_currency)

    assert status_code == 200, f"Expected 200 but got {status_code}"

    # Assert
    # Schema validation
    validated = LatestRatesSuccess.model_validate(response_json)
    logger.info("Response successfully validated against LatestRatesSuccess schema")

    # Contract assertions
    assert validated.result == "success"
    assert validated.base_code == base_currency

    assert base_currency in validated.conversion_rates
    assert validated.conversion_rates[base_currency] == 1

    assert validated.time_next_update_unix > validated.time_last_update_unix

    assert validated.conversion_rates["USD"] > 0
    for currency, rate in validated.conversion_rates.items():
        assert isinstance(currency, str)
        assert isinstance(rate, (int, float)), f"Rate for {currency} is not numeric"

    logger.info(f"Test passed for base currency: {base_currency}")

@pytest.mark.parametrize(
    "base,target,amount",
    [
        ("USD", "EUR", 1),
        ("EUR", "GBP", 10),
        ("GBP", "USD", 100),
    ],
)
@pytest.mark.smoke
def test_pair_conversion_success(base, target, amount):
    # Arrange
    logger.info(
        "Testing pair conversion: %s → %s (amount=%s)",
        base,
        target,
        amount,
    )

    # Act
    status, payload = convert_pair(base, target, amount)

    # Assert
    assert status == 200, f"Expected 200 but got {status}"

    validated = PairConversionSuccess.model_validate(payload)
    logger.info("Pair conversion response validated successfully")

    assert validated.result == "success"
    assert validated.base_code == base
    assert validated.target_code == target

    assert validated.conversion_rate > 0
    assert validated.conversion_result > 0

    expected = validated.conversion_rate * amount
    assert validated.conversion_result == pytest.approx(expected, rel=1e-6) #allow a relative error of for floating point arithmetics

    assert validated.time_next_update_unix > validated.time_last_update_unix

    logger.info("Pair conversion test passed: %s → %s", base, target)

@pytest.mark.parametrize(
    "base,target,amount",
    [
        ("USD", "GBP", 100),
        ("EUR", "USD", 50),
        ("GBP", "EUR", 25),
    ],
)
@pytest.mark.smoke
def test_pair_conversion_result_matches_latest_rates(base, target, amount):
    # Arrange - Fetch rate, e.g. 1.18 from first endpoint
    logger.info("Fetching latest rates for: %s", base)

    status_latest, latest_payload = get_latest_rates(base)
    latest = LatestRatesSuccess.model_validate(latest_payload)
    source_rate = latest.conversion_rates[target]

    logger.info("Rate from get_latest_rates: 1 %s = %s %s",base, source_rate, target,)

    # Act
    logger.info("Calling pair conversion endpoint: %s → %s (amount=%s)",base, target, amount,)

    status_pair, pair_payload = convert_pair(base, target, amount)

    pair = PairConversionSuccess.model_validate(pair_payload)

    # Assert
    expected_result = source_rate * amount

    logger.info("Expected result (%s × %s) = %s",source_rate, amount, expected_result,)
    logger.info("Actual result from /pair: %s",pair.conversion_result,)

    assert pair.conversion_rate == pytest.approx(source_rate, rel=1e-6)
    assert pair.conversion_result == pytest.approx(expected_result, rel=1e-6)

    assert pair.time_next_update_unix > pair.time_last_update_unix

    logger.info("Cross-endpoint consistency test passed: %s → %s (amount=%s)",base, target, amount,)

@pytest.mark.parametrize(
    "base,year,month,day",
    [
        ("USD", 2020, 1, 1),
        ("EUR", 2021, 6, 15),
        ("GBP", 2022, 12, 31),
    ],
)
@pytest.mark.smoke
def test_historical_rates_not_available_on_plan(base, year, month, day):
    # Arrange
    logger.info("Testing historical rates access restriction for %s on %04d-%02d-%02d",base, year, month, day,)

    # Act
    status, payload = get_historical_rates(base, year, month, day)

    # Assert
    assert status in (401, 403), f"Expected authorization error but got {status}"
    assert payload is not None, "Expected error payload"

    validated_error = HistoricalRatesErrorResponse.model_validate(payload)
    logger.info("Error response validated successfully")

    assert validated_error.result == "error"
    assert validated_error.error_type

    logger.info(
        "Historical endpoint correctly rejected request due to plan limitations "
        "(error_type=%s)",
        validated_error.error_type,
    )

@pytest.mark.parametrize(
    "expected_currency",
    ["USD", "EUR", "GBP"],
)
@pytest.mark.smoke
def test_supported_codes_success(expected_currency):
    # Arrange
    logger.info("Testing supported currency codes endpoint (expecting %s)",expected_currency,)

    # Act
    status, payload = get_supported_codes()

    # Assert
    assert status == 200, f"Expected 200 but got {status}"

    validated = SupportedCodesSuccess.model_validate(payload)

    assert validated.result == "success"

    for entry in validated.supported_codes:
        logger.debug("Supported code entry: %s", entry)
        code, description = entry

        assert isinstance(code, str) #code is string, e.g. USD
        assert len(code) == 3 # all codes are XYZ
        assert isinstance(description, str)
        assert description.strip() # evals to false if string has no whitespace, i.e. doesn't look like a description

    assert any(
        code == expected_currency
        for code, _ in validated.supported_codes
    ), f"{expected_currency} not found in supported codes"

    logger.info(
        "Supported codes test passed (verified presence of %s)",
        expected_currency,
    )