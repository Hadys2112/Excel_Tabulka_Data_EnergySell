# Excel_Tabulka_Data_EnergySell

Predáavanie energie spájanie viacerích programových dát do jedného analýzového excelu.

## Prevod CSV do Excelu

Skript `converter.py` prevedie exportované CSV dáta do jedného hárku Excelu so stĺpcami:

- Čas
- aFFR +
- aFFR -
- aFFR rezervace €/MW (marginal)
- aFFR rezervace €/MW (average)
- aFFR aktivace €/MWh
- aFFR objem MWh (MW)
- mFFR +
- mFFR -
- mFFR rezervace €/MW (standard)
- mFFR rezervace €/MW (specific)
- mFFR aktivace €/MWh
- mFFR objem MWh (MW)

Skript sa snaží mapovať aj bežné alternatívne názvy stĺpcov (viď `COLUMN_MAPPING`).

### Použitie

1. Nainštalujte závislosti:
   ```bash
   pip install -r requirements.txt
   ```
2. Spustite prevod. Predvolený výstup je `vystup.xlsx` s listom `Data`:
   ```bash
   python converter.py vstup.csv
   ```
3. Môžete určiť názov výstupu aj listu:
   ```bash
   python converter.py vstup.csv vystup.xlsx --sheet-name "aFFR a mFFR"
   ```

Ak chýbajú požadované stĺpce, skript vypíše chýbajúce názvy, ktoré treba doplniť alebo pridať do mapovania.
