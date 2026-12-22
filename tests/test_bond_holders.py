import io
import zipfile

import pandas as pd
import pytest

import bond_holders as b

T = {
 "SUBMISSION": "ACCESSION_NUMBER\tFILING_DATE\tSUB_TYPE\tREPORT_DATE\n"
   "A1\t27-AUG-2026\tNPORT-P\t30-JUN-2026\nA2\t10-SEP-2026\tNPORT-P/A\t30-JUN-2026\nB1\t28-AUG-2026\tNPORT-P\t30-JUN-2026\nC1\t29-SEP-2026\tNPORT-P\t31-JUL-2026\n",
 "REGISTRANT": "ACCESSION_NUMBER\tCIK\tREGISTRANT_NAME\nA1\t1\tVanguard Bond Index Funds\nA2\t1\tVanguard Bond Index Funds\nB1\t2\tNomura High Income Fund\nC1\t3\tSmall Trust\n",
 "FUND_REPORTED_INFO": "ACCESSION_NUMBER\tSERIES_NAME\tSERIES_ID\tNET_ASSETS\nA1\tCorporate Index\tS1\t1000\nA2\tCorporate Index\tS1\t1000\nB1\tHigh Income\tS2\t200\nC1\tBalanced\tN/A\t500\n",
 "FUND_REPORTED_HOLDING": "ACCESSION_NUMBER\tHOLDING_ID\tISSUER_NAME\tISSUER_TITLE\tISSUER_CUSIP\tBALANCE\tUNIT\tCURRENCY_CODE\tCURRENCY_VALUE\tEXCHANGE_RATE\tPAYOFF_PROFILE\tASSET_CAT\n"
   "A1\t1\tOracle Corp\tOracle 5%\t68389XAA1\t999\tPA\tUSD\t999\t\tLong\tDBT\n"        # replaced by the amendment A2
   "A2\t2\tOracle Corp\tOracle 5%\t68389XAA1\t100\tPA\tUSD\t80\t\tLong\tDBT\n"
   "A2\t3\tOracle Corp\tORCL common\t68389X105\t10\tNS\tUSD\t1000\t\tLong\tEC\n"      # shares: left out
   "B1\t4\tCoreWeave Inc\tCRWV 9%\t21873SAB4\t50\tPA\tUSD\t45\t\tLong\tDBT\n"
   "B1\t5\tORACLE CORP\tOracle 7% \"new\"\t000000000\t20\tPA\tUSD\t18\t\tLong\tDBT\n"
   "B1\t6\tCoreWeave Inc\tCRWV EUR 8.5%\t000000000\t10\tPA\tEUR\t11\t0.8\tLong\tDBT\n"
   "B1\t7\tOracle Corp Japan\tbond\t000000000\t10\tPA\tJPY\t9\t150\tLong\tDBT\n"
   "B1\t9\tVANTAGE ORACLE TX\tVANTAGE ORACLE TX\t000000000\t30\tPA\tUSD\t29\t\tLong\tLON\n"
   "B1\t10\tRoyal Bank of Canada into Oracle Corp.\tnote\t78017W437\t7\tNS\tUSD\t700\t\tLong\tSN\n"
   "C1\t8\tOracle Corp\tcredit default swap\tN/A\t1\tNC\tUSD\t2\t\tN/A\tDCR\n",
 "DEBT_SECURITY": "HOLDING_ID\tMATURITY_DATE\tANNUALIZED_RATE\n2\t01-JAN-2036\t5\n4\t01-FEB-2031\t9\n",
}


def make(path, tables=T):
    with zipfile.ZipFile(path, "w") as z:
        for k, v in tables.items():
            z.writestr(f"{k}.tsv", v)
    return str(path)


def test_the_amendment_replaces_the_original_and_shares_are_left_out(tmp_path):
    d = b.holdings(make(tmp_path / "x.zip"))
    assert sorted(d.holding_id) == ["2", "4", "5", "6", "8", "9"]
    assert d[(d.node == "orcl") & ~d.derivative & ~d.linked].value.sum() == 98


def test_sums_prices_and_foreign_principal(tmp_path):
    s, fam, both = b.summarise(b.holdings(make(tmp_path / "x.zip")), "2026q3")
    s = s.set_index("node")
    assert s.principal_bn.crwv * 1e9 == pytest.approx(50 + 10 / 0.8)
    assert s.price_cents.crwv == pytest.approx(90)         # the euro bond isn't in the price
    assert s.price_cents.orcl == pytest.approx(100 * 98 / 120)
    assert s.derivative_rows.orcl == 1
    assert s.linked_mn.orcl == pytest.approx(29 / 1e6)      # the landlord's loan, kept apart
    assert set(fam[fam.node == "orcl"].family) == {"Vanguard", "Nomura High Income Fund"}


def test_funds_holding_both_and_the_harm_to_them(tmp_path):
    s, _, both = b.summarise(b.holdings(make(tmp_path / "x.zip")), "2026q3")
    assert list(both.fund) == ["High Income"]
    assert both.harm.iloc[0] == pytest.approx((56 - 0.4 * 62.5) / 200)
    assert s.set_index("node").share_held_by_funds_with_both.crwv == pytest.approx(1)


def test_a_changed_layout_stops_the_run(tmp_path):
    bad = dict(T, FUND_REPORTED_INFO=T["FUND_REPORTED_INFO"].replace("NET_ASSETS", "NETASSETS"))
    with pytest.raises(ValueError, match="layout has changed"):
        b.holdings(make(tmp_path / "x.zip", bad))


def test_styles():
    assert b.style("Vanguard Total Bond Market Index Fund") == "index"
    assert b.style("PIMCO High Yield Fund") == "high yield" and b.style("Fidelity Convertible Securities Fund") == "convertible"


def test_a_refusal_stops_at_once_and_says_why(tmp_path, monkeypatch):
    import urllib.error
    calls = []

    def refuse(req, timeout):
        calls.append(req.full_url)
        raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(b, "FOLDER", str(tmp_path))
    monkeypatch.setattr(b.urllib.request, "urlopen", refuse)
    with pytest.raises(SystemExit, match="403 Forbidden"):
        b.fetch(["2026q3"], "a contact")
    assert len(calls) == 1
