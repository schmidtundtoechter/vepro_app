### vepro_app

Diese App wurde für VEPRO geschrieben. 
Sie dienst als Ergänzung zu ERPNext 15 und soll alle UI Veränderungen am System beinhalten. 

Die drei wichtigsten Branches sind: 
main:      Hier findet man den komplett durchgetesteten und funktionierenden Code.
staging:   Code der durch SUT getestet wurde. Es muss noch durch VEPPRO selbst zur Migration in den Main-Branch freigegeben werden.
develop:   Code im Zwischenstadium befindet sich hier oder im passenden Feature Branch.

### Anpassungen

#### DocTypes (neu eingeführt)

| DocType | Typ | Beschreibung |
|---|---|---|
| `Produkte` | Child Table | Produktliste; wird im DocType „Kunde" als Tabelle eingebettet |
| `Abteilungstyp` | Stammdaten | Auswahlliste für Abteilungen; wird im DocType „Kontakt" als Link-Feld verwendet |
| `Auswahl Position` | Stammdaten | Positionsbezeichnungen; wird im DocType „Kontakt" als Link-Feld verwendet und automatisch in das native Feld `designation` übertragen |
| `Supportvertrag` | Stammdaten | Supportvertrags-Typen (`24/7`, `+3h`, `Standard`, `kein Supportvertrag`); wird im DocType „Kunde" als Link-Feld verwendet |
| `Einstellungen Vepro` | Single (Einstellungen) | App-weite Einstellungen; Felder: `obergrenze_ohne_freigabe` (Currency), `untergrenze_mit_freigabe` (Currency) |
| `Autoreservierung` | Reservierung | Reservierung eines Firmenwagens mit reservierendem Benutzer, Beginn/Ende, Fahrzeug, Status und Fahrtzweck; Kalender-/Gantt-Ansicht nutzt Beginn/Ende und zeigt den reservierenden Benutzer |

#### Custom Fields

**DocType: Kunde (`Customer`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_section_break_8lhrp` | Section Break | nach `image` | Abschnittswechsel „Produkttabelle" |
| `custom_produkte` | Table → `Produkte` | nach Abschnittswechsel | Tabelle mit verlinkten Produkten und Bemerkungen |
| `custom_supportvertrag` | Link → `Supportvertrag` | nach `customer_group` | Verknüpfungsfeld für den Supportvertrag |

**DocType: Kontakt (`Contact`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_auswahl_position` | Link → `Auswahl Position` | nach `salutation` (Anrede) | Auswahl der Position; Wert wird automatisch in das native Feld `designation` übertragen |
| `custom_ort` | Data | Zeile 10 | Ort des Kontakts |
| `custom_abteilung` | Link → `Abteilungstyp` | Zeile 11 | Abteilung des Kontakts |
| `custom_kunde` | Link → `Customer` | nach `custom_abteilung` | Zugeordneter Kunde; wird täglich automatisch aus den Dynamic Links befüllt |
| `custom_lieferant` | Link → `Supplier` | nach `custom_kunde` | Zugeordneter Lieferant |
| `custom_bemerkungen` | Small Text | Zeile 21 | Freitext-Bemerkungen |

**DocType: Anfrage (`Issue`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_produktkategorie` | Link → `Item Group` | nach `issue_split_from` | Produktkategorie |
| `custom_radiobutton_dlas` | Check | nach `issue_type` | DLAS; unabhängiges Checkfeld |
| `custom_radiobutton_bereitschaft` | Check | nach `custom_radiobutton_dlas` | Bereitschaft; unabhängiges Checkfeld |
| `custom_column_break_tcakl` | Column Break | nach `description` | Spaltenumbruch ohne Beschriftung |
| `custom_lösung` | Text Editor | nach `custom_column_break_tcakl` | Lösung neben der Beschreibung; fette Beschriftung und globale Suche aktiviert; ergänzt `resolution_details` |

Alle neuen Eingabefelder sind optional. Die Priorität (`priority`) erhält den Standardwert „Mittel“.
Das native Feld `issue_type` ist sichtbar und steht direkt nach der Produktkategorie. Für `customer` ist `fetch_if_empty` aktiviert: Der Kunde wird nur automatisch übernommen, wenn das Feld leer ist. Das native Feld `contact` im Abschnitt „Reference“ ist ausgeblendet; das eigene Feld `custom_kontakt` bleibt sichtbar.
Die nativen Felder `naming_series`, `issue_split_from`, `email_account`, `company` und `via_customer_portal` sind per Property Setter ausgeblendet.
Die Anpassungen werden beim Installieren bzw. Migrieren über Fixtures übernommen.

**DocType: Telefonnummer**

Das Checkfeld `custom_prevent_synchronisation` schützt Telefonnummern vor Änderungen und Löschung durch den Kontaktabgleich. Auch mit Anfragen verknüpfte Telefonnummern werden beim Abgleich nicht gelöscht. Beim Löschen des zugehörigen Kontakts bleiben geschützte Telefonnummern erhalten; ihre Kontaktverknüpfung wird entfernt.

#### Ausgeblendete native Felder

**DocType: Kontakt (`Contact`)**

| Feldname | Beschreibung |
|---|---|
| `status` | via Property Setter `hidden: 1` |
| `gender` | via Property Setter `hidden: 1` |
| `sync_with_google_contacts` | via Property Setter `hidden: 1` |
| `user` | via Property Setter `hidden: 1` |
| `middle_name` | via Property Setter `hidden: 1` |

**DocType: Angebot (`Quotation`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_ansprechperson_bei_vepro_east` | Link → `User` (Pflichtfeld) | nach `amended_from` | Ansprechperson bei Vepro-East |
| `custom_leistungszeitraum` | Data | nach `valid_till` | Standardwert: „Der Leistungszeitraum wird nach der Beauftragung mit dem Projektmanager individuell abgestimmt.“ |
| `custom_beschreibung` | Data | nach `custom_ansprechperson_bei_vepro_east` | Beschreibung |
| `custom_leistungsort` | Data | nach `custom_leistungszeitraum` | Standardwert: „Remote und vor Ort. Für den Einsatz vor Ort kommen die o.g. Nebenkosten zum Tragen.“ |
| `custom_incoterm_benutzen` | Check | nach `column_break_34` (vor `incoterm`) | Steuert Sichtbarkeit von `incoterm` und `named_place`; setzt Standardwert „CPT“ beim Aktivieren |

**DocType: Auftrag (`Sales Order`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_ansprechperson_bei_vepro_east` | Link → `User` (Pflichtfeld) | nach `amended_from` | Ansprechperson bei Vepro-East |
| `custom_leistungszeitraum` | Data | nach `delivery_date` | Kein Standardwert |
| `custom_beschreibung` | Data | nach `custom_ansprechperson_bei_vepro_east` | Beschreibung |
| `custom_leistungsort` | Data | nach `custom_leistungszeitraum` | Kein Standardwert |
| `custom_incoterm_benutzen` | Check | nach `column_break_49` (vor `incoterm`) | Steuert Sichtbarkeit von `incoterm` und `named_place`; setzt Standardwert „CPT“ beim Aktivieren |

**DocType: Ausgangsrechnung (`Sales Invoice`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_ansprechperson_bei_vepro_east` | Link → `User` (Pflichtfeld) | nach `amended_from` | Ansprechperson bei Vepro-East |
| `custom_leistungszeitraum` | Data | nach `due_date` | Kein Standardwert |
| `custom_beschreibung` | Data | nach `custom_ansprechperson_bei_vepro_east` | Beschreibung |
| `custom_leistungsort` | Data | nach `custom_leistungszeitraum` | Kein Standardwert |
| `custom_incoterm_benutzen` | Check | nach `column_break_55` (vor `incoterm`) | Steuert Sichtbarkeit von `incoterm` und `named_place`; setzt Standardwert „CPT“ beim Aktivieren |

**DocType: Lieferschein (`Delivery Note`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_ansprechperson_bei_vepro_east` | Link → `User` (Pflichtfeld) | nach `is_return` | Ansprechperson bei Vepro-East |
| `custom_incoterm_benutzen` | Check | nach `column_break_39` (vor `incoterm`) | Steuert Sichtbarkeit von `incoterm` und `named_place`; setzt Standardwert „CPT“ beim Aktivieren |

**DocType: Bestellung (`Purchase Order`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_ansprechperson_bei_vepro_east` | Link → `User` (Pflichtfeld) | nach `has_unit_price_items` | Ansprechperson bei Vepro-East |
| `custom_endkunde` | Link → `Customer` | nach `custom_ansprechperson_bei_vepro_east` | Endkunde; wird im Formular und beim Speichern aus dem Drop-Ship-Feld `customer` übernommen, sofern dieses gesetzt ist. Ohne Drop-Ship-Kunden bleibt der Wert erhalten und ist manuell auswählbar. |
| `custom_name_endkunde` | Data (schreibgeschützt) | nach `custom_endkunde` | Vollständiger Name des Endkunden; wird automatisch aus `custom_endkunde.customer_name` übernommen |
| `custom_anmerkung` | Data | direkt nach `schedule_date` | Anmerkung |

**DocType: Artikel (`Item`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_art_des_artikels` | Select (Pflichtfeld) | nach `stock_uom` | Artikelart nach VEPRO-Klassifizierung; Optionen: „Investitartikel“, „Mietartikel“, „Serviceartikel“ |
| `custom_provision` | Percent | nach `custom_art_des_artikels` | Provision in Prozent |

**DocType: Timesheet**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_verbundene_anfrage` | Link → `Issue` | nach `parent_project` | Verknüpfte Anfrage |
| `custom_kundenname` | Data | nach `customer` | Schreibgeschützt; wird aus `customer.customer_name` übernommen |

Die nativen Felder `currency` und `exchange_rate` sind ausgeblendet. Die Feldreihenfolge ist per Property Setter angepasst.

**DocType: Angebotsposition (`Quotation Item`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_not_included_in_total` | Check | nach `item_tax_template` | „nicht in Gesamtsumme aufnehmen“; der Artikelpreis wird nicht in die Gesamtsumme eingerechnet |
| `custom_gesetzter_preis` | Currency | nach `custom_not_included_in_total` | Frei festlegbarer Preis, der im Druckformat angezeigt werden kann |

**DocType: Auftragsposition (`Sales Order Item`)**

| Feldname | Feldtyp | Position | Beschreibung |
|---|---|---|---|
| `custom_not_included_in_total` | Check | nach `net_amount` | „nicht in Gesamtsumme aufnehmen“ |
| `custom_gesetzter_preis` | Currency | nach `custom_not_included_in_total` | Frei festlegbarer Preis, der im Druckformat angezeigt werden kann |

**DocTypes: Angebot, Auftrag, Ausgangsrechnung, Lieferschein (`Quotation`, `Sales Order`, `Sales Invoice`, `Delivery Note`)**

| Feldname | Beschreibung |
|---|---|
| `scan_barcode` | via Property Setter `hidden: 1` |

#### Server Scripts

Beide Server Scripts sind im Feld „Modul (für Export)“ dem Modul `vepro_app` zugeordnet.

| Name | Typ | Zeitplan | Beschreibung |
|---|---|---|---|
| `Kontakt Kunde Sync` | Scheduler Event | täglich 03:00 Uhr (`0 3 * * *`) | Durchsucht alle Kontakte mit leerem Feld `custom_kunde` und trägt automatisch den ersten verknüpften Kunden aus der Dynamic-Links-Tabelle ein |
| `Vertretung Freigabe täglich` | Scheduler Event | täglich 00:00 Uhr (`0 0 * * *`) | Gleicht Status und Rolle „Vepro Vertretung Freigabe“ anhand aller gültigen Vertretungen ab |

#### Client Scripts

| Name | DocType | Ereignis | Beschreibung |
|---|---|---|---|
| `Vertretung Freigabe sofort synchronisieren` | `Vertretung Freigabe` | nach dem Speichern (`after_save`) | Ruft denselben serverseitigen Abgleich wie das Scheduler-Script auf |

#### Workspace

| Name | Beschreibung |
|---|---|
| `VEPRO` | Eigener Workspace im Frappe Desk; Icon `color-review-points`; Bereich **Schnellzugriff** mit Links zu `Kunde`, `Kontakt`, `Adresse`, `Mitarbeiter`, `Lead`, `Projekt`, `Lieferant`; Bereich **Berichte** mit Links zu „Artikelbezogene Übersicht der Verkäufe“, „Kontakte nach Kunde“, „Telefonbuch“, „Adressen nach Ort“; Bereich **Hilfe** mit Links zu `App-Informationen`, `Anpassungen` und `Versionshistorie`; Bereich **Administration** mit Links zu `System Diagnostics` und `Einstellungen Vepro` |

#### Help Articles

| Name | Kategorie | Beschreibung |
|---|---|---|
| `App-Informationen` | VEPRO App | Allgemeine App-Informationen und Branch-Übersicht |
| `Anpassungen` | VEPRO App | DocTypes, Custom Fields, Workspace und Help Articles der vepro_app |
| `Versionshistorie` | VEPRO App | Changelog der vepro_app als HTML-Seite im Frappe Desk |

---

### Changelog

| Version | Datum | Änderungen |
|---|---|---|
| `0.1.1` | 2026-12-07 | V-290 speichert die aus dem Druck-CSS ermittelten Optionen pro Worker zwischen. Dadurch werden weitere Buchungen mit identischem Drucklayout schneller. |
| `0.1.0` | 2026-12-04 | V-290 speichert beim Buchen ein ZUGFeRD-PDF an der Ausgangsrechnung (Sales Invoice) und wählt es beim Öffnen des E-Mail-Dialogs vor. Der Ablauf gilt auch für die Automatische Wiederholung (Auto Repeat). |
| `0.0.80` | 2026-12-02 | Anfrage: `fetch_if_empty` für `customer` aktiviert; Checkfelder in „DLAS“ und „Bereitschaft“ umbenannt; `issue_type` sichtbar direkt nach Produktkategorie; natives Feld `contact` unter „Reference“ ausgeblendet |
| `0.0.79` | 2026-11-26 | DocType `Sales Invoice`: `from_date` und `to_date` nach `custom_abrechnungszeitraum` verschoben; nur bei ausgefülltem Leistungszeitraum Pflichtfelder |
| `0.0.78` | 2026-11-26 | DocType `Anfrage`: neues HTML-Feld `custom_vorgehensweise` mit einer Anleitung zur Auswahl bzw. Neuanlage von Telefonnummern und Kontakten |
| `0.0.77` | 2026-11-25 | Anfrage: Produktkategorie, Checkfelder für DLAS und Bereitschaft sowie Lösungsfeld ergänzt; Priorität standardmäßig „Mittel“, weitere Felder ausgeblendet. Telefonnummer: Synchronisierungsausschluss und Schutz von mit Anfragen verknüpften Nummern vor dem Löschen. |
| `0.0.76` | 2026-11-19 | DocType `Telefonnummer`: Telefonnummern ohne verknüpften Kontakt bleiben bei der Synchronisierung erhalten; nur kontaktgebundene Einträge werden abgeglichen |
| `0.0.75` | 2026-11-18 | System Settings: `rounding_method` verwendet standardmäßig „Commercial Rounding“; bestehende Einstellung wird bei der Migration angepasst |
| `0.0.74` | 2026-11-18 | DocType `Dunning`: neues Datumsfeld `custom_stichtag` („Fälligkeits-Datum“) nach `customer_name`; Fixture-Export und Versionshistorie ergänzt |
| `0.0.73` | 2026-11-13 | Neuer DocType `Telefonnummer`: Telefonnummern werden bei Kontaktänderungen synchronisiert; Kunde, Name komplett, Abteilung, Ort und Position werden aus dem Kontakt übernommen |
| `0.0.72` | 2026-11-10 | DocTypes `Angebot`, `Auftrag` und `Ausgangsrechnung`: `payment_terms_template` ist nur bei `is_return` = 0 Pflichtfeld |
| `0.0.71` | 2026-11-09 | Neuer app-eigener DocType `Autoreservierung` für Firmenwagenreservierungen mit Kalender- und Gantt-Ansicht; Zeitraum aus Beginn/Ende, Titel ist der reservierende Benutzer |
| `0.0.70` | 2026-10-27 | Bestellung (`Purchase Order`): Endkundenfelder `custom_endkunde` und `custom_name_endkunde` in die App aufgenommen; automatischer Abgleich des Endkunden mit dem Drop-Ship-Kunden im Formular und beim serverseitigen Speichern; ohne Drop-Ship-Kunden bleibt die manuelle Auswahl erhalten. Vollständiger Kundenname wird automatisch übernommen. Beide Server Scripts sind dem Modul `vepro_app` zugeordnet. |
| `0.0.69` | 2026-10-26 | DocType `Vertretung Freigabe`: Client Script löst nach dem Speichern denselben Status- und Rollenabgleich wie das tägliche Scheduler-Script aus; beide verwenden die gemeinsame API-Funktion `sync_vertretung_freigabe` |
| `0.0.68` | 2026-10-26 | DocTypes `Bestellung` (`Purchase Order`) und `Lieferschein` (`Delivery Note`): Pflichtfeld `custom_ansprechperson_bei_vepro_east` (Link auf `User`) nach `has_unit_price_items` bzw. `is_return`; alle fünf Felder sind Pflichtfelder und im Fixture-Export registriert |
| `0.0.67` | 2026-10-23 | DocType `Auftragsposition`: Währungsfeld `custom_gesetzter_preis` („gesetzter Preis“) nach `custom_not_included_in_total` |
| `0.0.66` | 2026-10-23 | DocType `Auftragsposition`: neues Kontrollkästchen `custom_not_included_in_total` („nicht in Gesamtsumme aufnehmen“) nach `net_amount` |
| `0.0.65` | 2026-10-22 | DocTypes `Timesheet`, `Artikel`, `Angebot` (Angebotsposition) und `Lieferantenauftrag`: Custom Fields `custom_verbundene_anfrage`, `custom_kundenname`, `custom_provision`, `custom_not_included_in_total`, `custom_gesetzter_preis` und `custom_anmerkung`; Timesheet-Felder `currency` und `exchange_rate` ausgeblendet und Feldreihenfolge angepasst; Beschreibungen der Angebotspositionsfelder aktualisiert |
| `0.0.64` | 2026-10-19 | DocTypes `Angebot`, `Auftrag` und `Ausgangsrechnung`: neues optionales Datenfeld `custom_beschreibung` („Beschreibung“) direkt nach `custom_ansprechperson_bei_vepro_east`; beide Felder sind im Fixture-Export registriert |
| `0.0.59` | 2026-10-07 | Server Script `Vertretung Freigabe täglich`: vollständiger Rollenabgleich; Entzug auch bei gelöschten oder deaktivierten Vertretungen und Vertreterwechsel; Status aller Dokumente wird aktualisiert |
| `0.0.58` | 2026-10-07 | DocType `Vertretung Freigabe`: Vertreter und Von sind Pflichtfelder; Erklärungstext rechts neben Vertreter; leeres Bis erlaubt unbefristete Aktivierung |
| `0.0.57` | 2026-10-06 | DocType `Vertretung Freigabe`: Rollenänderungen berücksichtigen Role Profiles und leeren den User-Cache |
| `0.0.56` | 2026-10-06 | DocType `Vertretung Freigabe`: tägliches Server Script aktiviert Vertretungen, wenn heute inklusive innerhalb von `Von` und `Bis` liegt |
| `0.0.55` | 2026-10-06 | DocType `Vertretung Freigabe`: tägliches Server Script aktiviert Vertretungen zum Startdatum und entzieht die Rolle nach Ablauf; Status wird aktualisiert |
| `0.0.54` | 2026-10-05 | DocType `Vertretung Freigabe`: Check-Feld heißt „Aktivieren“; schreibgeschütztes Statusfeld mit Standardwert; Aktivieren/Status sowie Von/Bis jeweils zweispaltig angeordnet |
| `0.0.53` | 2026-10-05 | Neuer DocType `Vertretung Freigabe` mit den Feldern `Vertreter` (Link auf User), `Vertretung aktiv`, `Von` und `Bis` |
| `0.0.52` | 2026-10-05 | DocType `Ausgangsrechnung`: Custom Fields `custom_leistungszeitraum` und `custom_leistungsort` ausgeblendet |
| `0.0.51` | 2026-10-01 | DocType `Ausgangsrechnung`: natives Feld `payment_terms_template` („Payment Terms Template“) erhält `no_copy: 0` („Keine Kopie“ ist deaktiviert) |
| `0.0.50` | 2026-10-01 | DocType `Ausgangsrechnung`: neue Data-Felder `custom_abrechnungszeitraum` („Leistungszeitraum“) unter `custom_leistungsort`, `custom_betreff_freitext` („Betreff (Freitext)“) darunter und schreibgeschütztes `custom_rechnungsart` („Rechnungsart“) unter `amended_from`; Rechnungsart ist in Listenansicht, Standardfilter und globaler Suche verfügbar |
| `0.0.49` | 2026-09-21 | DocType `Auftrag`: neues Custom Field `custom_zahlungsbedingung` (Small Text, „Zahlungsbedingung“) direkt unter `payment_schedule`; wird im Druckformat bei leerem Wert ausgeblendet |
| `0.0.48` | 2026-09-21 | DocType `Angebot`: neues Custom Field `custom_zahlungsbedingung` (Small Text, „Zahlungsbedingung“) direkt unter `payment_schedule`; wird im Druckformat bei leerem Wert ausgeblendet |
| `0.0.46` | 2026-09-15 | DocTypes `Angebot`, `Auftrag` und `Ausgangsrechnung`: Custom Field `custom_vor_ort` in `custom_leistungsort` („Leistungsort“) umbenannt; die Logik bleibt unverändert |
| `0.0.47` | 2026-09-15 | Doppelte Felder bereinigt: `custom_leistunsort` entfernt und vorhandene Werte nach `custom_leistungsort` übernommen |
| `0.0.44` | 2026-09-01 | DocType `Ausgangsrechnung`: Custom Fields `custom_leistungszeitraum` (Data) und `custom_vor_ort` (Check) nach `due_date`; DocType `Artikel`: neues Custom Field `custom_art_des_artikels` (Select, Pflichtfeld) nach `stock_uom` mit Optionen „Investitartikel“, „Mietartikel“, „Serviceartikel“ |
| `0.0.43` | 2026-08-31 | Workspace VEPRO: absolute URLs der drei Berichte-Links (`Item-wise Sales Register`, `Telefonbuch`, `Adressen nach Ort`) auf relative Pfade umgestellt (`/app/...`) |
| `0.0.42` | 2026-08-28 | Custom Field `custom_incoterm_benutzen` (Check, „Incoterm benutzen“) in `Angebot`, `Auftrag`, `Ausgangsrechnung`, `Lieferschein` – jeweils direkt vor `incoterm`; steuert Sichtbarkeit von `incoterm` und `named_place` via `depends_on`; Client Script setzt Standardwert „CPT“ beim Aktivieren und leert die Felder beim Deaktivieren; neue JS-Dateien `sales_order.js`, `sales_invoice.js`, `delivery_note.js` in `hooks.py` registriert |
| `0.0.41` | 2026-08-28 | Custom Fields `custom_leistungszeitraum` (Data, „Leistungszeitraum“) in `Angebot` nach `valid_till` (Standardwert vorausgefüllt) und in `Auftrag` nach `delivery_date` (kein Standardwert) |
| `0.0.40` | 2026-08-28 | Workspace VEPRO: neuer Abschnitt **Berichte** (zwischen Schnellzugriff und Hilfe) mit Links zu „Artikelbezogene Übersicht der Verkäufe“, „Kontakte nach Kunde“, „Telefonbuch“ und „Adressen nach Ort“; „Kontakte nach Kunde“ aus Schnellzugriff entfernt; Custom Fields `custom_vor_ort` (Check, „vor Ort“) in `Angebot` nach `valid_till` und in `Auftrag` nach `delivery_date` |
| `0.0.39` | 2026-08-11 | DocTypes `Angebot`, `Auftrag`, `Ausgangsrechnung`: Feld `payment_terms_template` als Pflichtfeld gesetzt (Property Setter `reqd: 1`) |
| `0.0.38` | 2026-08-06 | DocTypes `Ausgangsrechnung`, `Angebot`, `Auftrag`: diverse Felder ausgeblendet und Feldreihenfolge via Property Setter angepasst; Custom Fields `custom_zu_haenden_von` (Angebot, Data, „zu Händen von") und `custom_column_break_jnybe` (Auftrag, Column Break) als Fixtures registriert |
| `0.0.37` | 2026-08-03 | Neuer Single-DocType `Einstellungen Vepro` mit Feldern `obergrenze_ohne_freigabe` und `untergrenze_mit_freigabe` (Currency); Workspace VEPRO: Shortcut „Einstellungen Vepro" unter Administration |
| `0.0.36` | 2026-08-03 | DocTypes `Angebot`, `Auftrag`, `Ausgangsrechnung`, `Lieferschein`: Feld `scan_barcode` ausgeblendet via Property Setter `hidden: 1` |
| `0.0.35` | 2026-07-29 | Alle 12 manuellen Property Setter sowie Custom Field `custom_lieferant` korrekt als App-Fixtures registriert (Deinstallation macht Änderungen rückgängig); DocType `Kontakt`: 5 native Felder ausgeblendet (`status`, `gender`, `sync_with_google_contacts`, `user`, `middle_name`) via Property Setter `hidden: 1` |
| `0.0.34` | 2026-07-20 | DocType `Kontakt`: neues Custom Field `custom_lieferant` (Link → `Supplier`) nach `custom_kunde`, mit Feldbeschreibung |
| `0.0.33` | 2026-07-06 | DocType `Kontakt`: Standard-Filter `Status` entfernt (Property Setter `in_standard_filter: 0`); Custom Field `custom_kunde` mit Option „In Standard Filter" versehen |
| `0.0.32` | 2026-07-03 | DocType `Kontakt`: neues Custom Field `custom_kunde` (Link → `Customer`) nach `custom_abteilung`, mit Feldbeschreibung; Server Script `Kontakt Kunde Sync` (Scheduler Event, täglich 03:00 Uhr): befüllt `custom_kunde` automatisch aus den Dynamic Links |
| `0.0.31` | 2026-06-24 | DocType `Adresse`: Feldbeschreibungen (blau) für `address_title` (Person/Firma), `address_line1` (Straße + Hausnummer) und `address_line2` (zusätzliche Adresszeile) als Property Setter |
| `0.0.30` | 2026-06-24 | Workspace VEPRO: neuer Shortcut **Kontakte nach Kunde** (Typ: Report) im Abschnitt **Schnellzugriff** direkt nach „Kontakt“ |
| `0.0.29` | 2026-06-24 | Neuer Script Report **Kontakte nach Kunde**: filtert Kontakte anhand des verknüpften Kunden (Child-Table `Dynamic Link`); Filter-Feld als `Link`-Feld mit Autocomplete |
| `0.0.28` | 2026-06-15 | DocType `Kunde`: 3 neue Custom Fields nach `custom_supportvertrag` – `custom_telefonnummer` (Telefonnummer, Data), `custom_e_mail_adresse` (E-Mail-Adresse, Data), `custom_website` (Website, Data) |
| `0.0.27` | 2026-06-15 | Workspace VEPRO: neuer Abschnitt **Administration** mit Shortcut **System Diagnostics** → `/system_diagnostics` (relative URL, funktioniert auf jeder Site) |
| `0.0.26` | 2026-06-15 | App `sut_app_core` installiert (Branch: `main`); Modul `site_branding` aus `vepro_app` entfernt (hooks.py, modules.txt, Ordner, JS-Datei) – Funktionalität liegt jetzt vollständig in `sut_app_core`; Bugfix `devcontainer.json`: grep-Bedingung in `postStartCommand` auf `d-code-vepro.localhost` korrigiert, damit wkhtmltopdf den Hostnamen auflösen kann (HostNotFoundError bei PDF-Generierung) |
| `0.0.25` | 2026-06-04 | Feldbeschreibungen für `custom_auswahl_position` und natives Feld `designation` (Position) im DocType `Kontakt` hinzugefügt; neues Fixture `property_setter.json` für Standard-Feldbeschreibung |
| `0.0.24` | 2026-06-01 | Neuer DocType `Auswahl Position` (Stammdaten für Positionsbezeichnungen); neues Custom Field `custom_auswahl_position` (Link → `Auswahl Position`) im DocType `Kontakt` nach `salutation`; Client Script `public/js/contact.js`: Wert wird bei Auswahl automatisch in das native Feld `designation` übertragen |
| `0.0.23` | 2026-06-01 | Bugfix: Help Articles `App-Informationen` und `Anpassungen` – `author`-Feld auf `l.maeurer@schmidtundtoechter.com` gesetzt (war `user_fullname`-Platzhalter → Fixture-Import schlug auf neuen Systemen fehl → "Page not found") |
| `0.0.22` | 2026-06-01 | Bugfix: Workspace VEPRO – Hilfe-Shortcuts (`App-Informationen`, `Anpassungen`, `Versionshistorie`) verwendeten falsches Feld `link_to` statt `url`; nach `export-doc` korrigiert – Links funktionieren jetzt auch auf neuen Sites nach `bench migrate` |
| `0.0.21` | 2026-05-28 | Neue Help Articles `App-Informationen` und `Anpassungen` (Kategorie `VEPRO App`) als Fixtures; Workspace VEPRO: Hilfe-Shortcuts auf öffentliche Routen umgestellt; Reihenfolge im Bereich **Hilfe**: App-Informationen, Anpassungen, Versionshistorie |
| `0.0.20` | 2026-05-28 | Workspace VEPRO: Shortcut „Versionshistorie" in neuen Abschnitt **Hilfe** verschoben; Abschnitt **Schnellzugriff** nur noch mit DocType-Links |
| `0.0.19` | 2026-05-28 | Help Article `Versionshistorie` (Kategorie `VEPRO App`) als Fixture; README-Inhalt als HTML im Frappe Desk; Workspace-Shortcut; Client Script `public/js/customer.js` für Hintergrundfarbe von `custom_supportvertrag` (24/7 → grün, +3h → gelb, Standard → blau, kein Supportvertrag → rot); eingebunden via `doctype_js`-Hook |
| `0.0.18` | 2026-05-27 | Version-Bump |
| `0.0.17` | 2026-05-21 | `pdf_utils.py`: HostNotFoundError dauerhaft behoben – Verarbeitungsreihenfolge korrigiert: `scrub_urls()` wird nun manuell aufgerufen, danach erst Hostnamen per Regex durch `127.0.0.1` ersetzt; Frappe's `get_pdf()` wird umgangen, sodass `scrub_urls()` nicht ein zweites Mal läuft und die Ersetzung rückgängig macht |
| `0.0.16` | 2026-05-21 | Version-Bump für site_branding-Release |
| `0.0.15` | 2026-05-21 | Neues Modul `site_branding`: DocType `Site Branding Rule` zur umgebungsabhängigen Steuerung von Custom-CSS und optischen Badges im Frappe-Desk; Matching per Hostname oder URL (Host Equals, Host Contains, URL Contains, Regex); Priorität steuerbar; Standard-Regeln für DEV, TEST, STAGE und PROD werden beim Migrate automatisch angelegt (`setup.py`); clientseitige Auswertung via `site_branding.js` (eingebunden über `app_include_js`) |
| `0.0.14` | 2026-05-19 | Neues Feld `bemerkungen` (Data) im DocType `Supportvertrag` hinzugefügt |
| `0.0.13` | 2026-05-19 | `pdf_utils.py`: HostNotFoundError dauerhaft behoben – Hostname im HTML wird vor wkhtmltopdf-Übergabe durch `127.0.0.1` ersetzt; `load-error-handling: ignore` wird im Code erzwungen |
| `0.0.12` | 2026-05-18 | `custom_bemerkungen` im DocType `Contact` von `Data` auf `Small Text` geändert |
| `0.0.9` | 2026-05-12 | Neuer DocType `Supportvertrag` mit 4 Stammdaten-Dokumenten; `custom_supportvertrag` von `Select` auf `Link → Supportvertrag` umgestellt |
| `0.0.8` | 2026-05-11 | `custom_supportvertrag` von `Data` auf `Select` geändert; Optionen: `24/7`, `+3h`, `Standard`, `kein Supportvertrag` |
| `0.0.7` | 2026-05-11 | Workspace VEPRO: Schnellzugriffe für `Adresse`, `Mitarbeiter`, `Lead` und `Projekt` ergänzt; Karte „Stammdaten" entfernt |
| `0.0.6` | 2026-05-11 | Workspace VEPRO mit Shortcuts (`Kunde`, `Kontakt`) und Karte „Stammdaten" befüllt |
| `0.0.5` | 2026-05-08 | Versionsbump |
| `0.0.4` | 2026-05-08 | Workspace VEPRO angelegt (leer); Icon auf `color-review-points` gesetzt |
| `0.0.3` | 2026-05-08 | Alle Custom Fields in einer Fixture zusammengefasst (`Customer` + `Contact`) |
| `0.0.2` | 2026-05-08 | Custom Field `custom_supportvertrag` im DocType `Customer` hinzugefügt; README erweitert |
| `0.0.1` | 2026-05-08 | Custom Fields für `Customer` und `Contact`; neue DocTypes `Abteilungstyp` und `Produkte` |

---

### Installation

#### ZUGFeRD-PDF und E-Mail (V-290)

- Auf der Site muss die EU E-Invoice App (`eu_einvoice`) mit einem für ZUGFeRD eingerichteten Rechnungsprofil verfügbar sein. VEPRO verwendet das Standard-Druckformat der Ausgangsrechnung (Sales Invoice). Für PDF/A-3 benötigt die EU E-Invoice App eine funktionsfähige Ghostscript-Einrichtung.
- Beim Buchen speichert VEPRO das PDF mit eingebetteter, zur Rechnung passender XML als privaten Dateianhang. Schlägt die Erzeugung oder Ablage fehl, bricht ERPNext die Buchung mit einem Hinweis ab. Dies gilt auch für die Automatische Wiederholung (Auto Repeat), sobald sie den Beleg bucht. Entwürfe erhalten den Anhang bei der späteren Buchung.
- Beim ersten PDF für ein Drucklayout wertet jeder Worker das Druck-CSS aus. Bei weiteren Buchungen mit identischem CSS verwendet er die ermittelten Druckoptionen erneut. PDF und Rechnungs-XML werden weiterhin für jede Rechnung erzeugt.
- Ohne ZUGFeRD-fähiges Profil bleibt der bisherige Buchungsablauf bestehen. Das Profil `XRECHNUNG` liefert eine separate XML. Bereits gebuchte Rechnungen werden nicht verändert. Liegt dort ein passendes PDF vor, kann es der E-Mail-Dialog anhand der eingebetteten XML erkennen.
- **Dokumentendruck anhängen** (Attach Document Print, `attach_document_print`) ist bei einem neuen E-Mail-Entwurf aus. Bei einer gebuchten Rechnung ist ein verfügbares ZUGFeRD-PDF vorausgewählt. Mitarbeitende können die Auswahl ändern. **Verwerfen** (Discard) setzt die Wahl für das nächste Öffnen zurück. Fehlt das PDF, erscheint ein Hinweis.
- Für bestehende Installationen `bench --site <site> migrate` ausführen und die Webprozesse nach dem Update neu laden. Bei der Abnahme mit einer gültigen Testrechnung den PDF-Anhang und den E-Mail-Dialog prüfen.

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app vepro_app
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/vepro_app
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
