# Honeycomb Pattern Generator

Dieses kleine Python-Programm erzeugt ein Wabenmuster ("Honeycomb") als DXF-Datei.\
Es bietet eine grafische Oberfläche auf Basis von `tkinter`, in der die wichtigsten\
Parameter bequem eingetragen werden können.

## Voraussetzungen

- Python 3
- [ezdxf](https://pypi.org/project/ezdxf/) zum Erzeugen der DXF-Datei

Installiere die Abhängigkeit mit:

```bash
pip install ezdxf
```

## Verwendung

Starte das Programm mit:

```bash
python Muster-Generator.pyw
```

In der Oberfläche können folgende Einstellungen vorgenommen werden:

- **Hexagon-Seitenlänge** in Millimetern
- **Spalt** zwischen benachbarten Hexagon-Kanten
- **Anzahl Spalten** und **Reihen**
- Optional einen **Mittelpunkt** einzeichnen (global oder im mittlersten Hexagon)
- Eine **Vorschau** des generierten Musters anzeigen

Nutze "Vorschau aktualisieren", um das Muster in der Anwendung zu sehen. Anschließend kann mit "DXF speichern" eine Datei erzeugt werden.

## Lizenz

Dieses Projekt steht ohne ausdrückliche Lizenzierung zur Verfügung.
