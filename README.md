# ISO 20022 address check

Since 14 November 2026, SWIFT refuses cross-border payments (CBPR+) whose postal address is only free text: town and country need their own fields. This script reads a pacs.008 or pain.001 file, lists the addresses that would be refused, and proposes the missing town and country only when the text settles it.

    python check.py example_pacs008.xml

    INV-1002 | Cdtr | Example Pelli SA | town or country not in its own field | Lugano | CH | town written after a postcode
    INV-1003 | Cdtr | Example Druck | town or country not in its own field | - | DE | town not recognised: ask the client

The file is only read. A person confirms every proposal.

## Trial

20,000 **invented** addresses, built from real town names in 20 countries. The street often carries the name of another town of the same country (Rue de Lausanne, in Geneva).

| Address in free text | Right town and country | Wrong | "Ask the client" |
|---|---|---|---|
| Postcode, town, country | 99.9 % | 0.0 % | 0.0 % |
| Town and country, no postcode | 72.2 % | 0.1 % | 27.7 % |
| No country | 0.0 % | 0.1 % | 99.9 % |
| Town misspelt | 6.5 % | 2.1 % | 91.3 % |
| All | 71.5 % | 0.2 % | 28.3 % |

What the trial taught me: my first version proposed the town of the street name when the real town was misspelt (26 % wrong on those). Now, when there is a postcode followed by an unknown town, it asks.

## Limits

- Invented addresses, and the towns come from the same list the script uses: real files would give lower figures.
- Towns above 5,000 inhabitants only. The name proposed is the GeoNames name (Geneva for Genève).
- Checks town, country and the two free lines of 70 characters, for debtor and creditor. Not the banks, not the other rules of the message, not SIC or SEPA.

`python trial.py` gives the figures again, `pytest` runs the 5 tests. Python only. Towns: GeoNames, CC BY 4.0.
