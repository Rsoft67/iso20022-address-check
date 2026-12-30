import xml.etree.ElementTree as ET
from check import check, load, propose
T, C = load()

def test_street_named_after_another_town():
    assert propose(["Rue de Lausanne 45", "1201 Genève", "Suisse"], None, T, C)[:2] == ("Geneva", "CH")

def test_no_country_is_never_guessed():
    assert propose(["Station Street 4", "12345 Paris"], None, T, C)[:2] == (None, None)

def test_two_towns_without_postcode_asks():
    assert propose(["Rue de Lausanne 45", "Genève, Switzerland"], None, T, C)[0] is None

def test_misspelt_town_does_not_take_the_town_of_the_street():
    assert propose(["Rue de Lausanne 45", "1201 Genve", "Suisse"], None, T, C)[0] is None

def test_file_reports_only_the_addresses_that_would_be_refused():
    r = check(ET.parse("example_pacs008.xml").getroot(), T, C)
    assert [(x[0], x[1], x[4], x[5]) for x in r] == [("INV-1002", "Cdtr", "Lugano", "CH"), ("INV-1003", "Cdtr", None, "DE"), ("INV-1004", "Dbtr", "Lyon", "FR")]
