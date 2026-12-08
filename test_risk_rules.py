from risk_rules import label_risk, score_transaction


# ---------------------------------------------------------------------------
# Shared base transaction: all signals at their safest values -> score 0
# ---------------------------------------------------------------------------

BASE = {
    "device_risk_score": 10,   # < 40: no points
    "is_international": 0,
    "amount_usd": 100,          # < 500: no points
    "velocity_24h": 1,          # < 3: no points
    "failed_logins_24h": 0,
    "prior_chargebacks": 0,
}


def tx(**overrides):
    return {**BASE, **overrides}


# ---------------------------------------------------------------------------
# Existing tests (preserved)
# ---------------------------------------------------------------------------

def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    assert score_transaction(tx(amount_usd=1200)) >= 25


# ---------------------------------------------------------------------------
# Clean baseline
# ---------------------------------------------------------------------------

def test_clean_transaction_scores_zero():
    assert score_transaction(BASE) == 0


# ---------------------------------------------------------------------------
# Device risk
# ---------------------------------------------------------------------------

def test_high_device_risk_adds_25():
    assert score_transaction(tx(device_risk_score=80)) == 25


def test_mid_device_risk_adds_10():
    assert score_transaction(tx(device_risk_score=50)) == 10


def test_low_device_risk_adds_nothing():
    assert score_transaction(tx(device_risk_score=39)) == 0


# ---------------------------------------------------------------------------
# International flag
# ---------------------------------------------------------------------------

def test_international_adds_15():
    assert score_transaction(tx(is_international=1)) == 15


def test_domestic_adds_nothing():
    assert score_transaction(tx(is_international=0)) == 0


# ---------------------------------------------------------------------------
# Amount
# ---------------------------------------------------------------------------

def test_large_amount_adds_25():
    assert score_transaction(tx(amount_usd=1000)) == 25


def test_mid_amount_adds_10():
    assert score_transaction(tx(amount_usd=500)) == 10


def test_small_amount_adds_nothing():
    assert score_transaction(tx(amount_usd=499)) == 0


# ---------------------------------------------------------------------------
# Velocity
# ---------------------------------------------------------------------------

def test_high_velocity_adds_20():
    assert score_transaction(tx(velocity_24h=6)) == 20


def test_mid_velocity_adds_5():
    assert score_transaction(tx(velocity_24h=3)) == 5


def test_low_velocity_adds_nothing():
    assert score_transaction(tx(velocity_24h=2)) == 0


# ---------------------------------------------------------------------------
# Failed logins
# ---------------------------------------------------------------------------

def test_high_failed_logins_adds_20():
    assert score_transaction(tx(failed_logins_24h=5)) == 20


def test_mid_failed_logins_adds_10():
    assert score_transaction(tx(failed_logins_24h=2)) == 10


def test_no_failed_logins_adds_nothing():
    assert score_transaction(tx(failed_logins_24h=0)) == 0


# ---------------------------------------------------------------------------
# Prior chargebacks (both branches)
# ---------------------------------------------------------------------------

def test_prior_chargebacks_2_adds_20():
    assert score_transaction(tx(prior_chargebacks=2)) == 20


def test_prior_chargebacks_1_adds_5():
    assert score_transaction(tx(prior_chargebacks=1)) == 5


def test_prior_chargebacks_0_adds_nothing():
    assert score_transaction(tx(prior_chargebacks=0)) == 0


# ---------------------------------------------------------------------------
# Combined signals
# ---------------------------------------------------------------------------

def test_combined_mid_signals_exact_score():
    # device=50 (+10) + intl (+15) + amt=750 (+10) + vel=4 (+5)
    # + logins=3 (+10) + prior_cb=1 (+5) = 55
    assert score_transaction(tx(
        device_risk_score=50,
        is_international=1,
        amount_usd=750,
        velocity_24h=4,
        failed_logins_24h=3,
        prior_chargebacks=1,
    )) == 55


def test_all_risk_signals_cap_at_100():
    # raw = 25+15+25+20+20+20 = 125, capped at 100
    assert score_transaction(tx(
        device_risk_score=80,
        is_international=1,
        amount_usd=1200,
        velocity_24h=7,
        failed_logins_24h=6,
        prior_chargebacks=2,
    )) == 100


# ---------------------------------------------------------------------------
# Score clamp: cannot exceed 100 or go below 0
# ---------------------------------------------------------------------------

def test_score_floor_is_zero():
    assert score_transaction(BASE) == 0


def test_score_ceiling_is_100():
    result = score_transaction(tx(
        device_risk_score=80,
        is_international=1,
        amount_usd=1200,
        velocity_24h=7,
        failed_logins_24h=6,
        prior_chargebacks=2,
    ))
    assert result <= 100


# ---------------------------------------------------------------------------
# Classification boundary tests (calling label_risk directly)
# ---------------------------------------------------------------------------

def test_label_risk_boundary_29_is_low():
    assert label_risk(29) == "low"


def test_label_risk_boundary_30_is_medium():
    assert label_risk(30) == "medium"


def test_label_risk_boundary_59_is_medium():
    assert label_risk(59) == "medium"


def test_label_risk_boundary_60_is_high():
    assert label_risk(60) == "high"
