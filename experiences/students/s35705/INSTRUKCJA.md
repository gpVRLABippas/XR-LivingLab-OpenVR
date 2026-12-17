# Wystawa na leśnej polanie – Blisko–daleko (MBCT)

* **Autor:** Mateusz Małolepszy (`s35705`)
* **Rok:** 2026
* **Licencja kodu:** GPL-3.0
* **Baza:** minimalny szablon XR Living Lab IP PAN (Vizard 8.3.1)

## Koncepcja psychologiczna
* **Wybrane środowisko VR:** Wystawa na leśnej polanie.
* **Wybrane ćwiczenie (MBCT):** Blisko–daleko – elastyczne kierowanie uwagą.
* **Cel psychologiczny:** poszerzanie pola uwagi i wychodzenie z „tunelowego” skupienia na jednym bodźcu lub napięciu.
* **Mechanizm działania:** świadome przenoszenie uwagi między trzema planami głębi (blisko → średnio → daleko → cała kompozycja), bez wymuszania ruchu kamery.
* **Rola sztuki:** obiekty artystyczne na trzech dystansach porządkują skalę głębi i działają jako konkretne punkty odniesienia dla uwagi (bliski detal, rzeźba w średnim planie, monumentalna rama na tle lasu).

## Uruchomienie i sterowanie
Otwórz `main.py` w WorldViz Vizard 8.3.1, naciśnij **F5** i wybierz `Desktop / Monitor` lub `VR / Gogle (OpenXR)`.

| Klawiatura | Kontroler Quest | Działanie |
|---|---|---|
| Strzałki | Ruch głowy | Rozglądanie |
| ENTER | A | Start sesji (marker START) |
| SPACE | Prawy spust | Znacznik testowy (marker TEST) |
| E | B | Zakończenie (marker END) |
| R | — | Reset i powrót do widoku początkowego |
| HOME | — | Przywrócenie widoku na monitorze |
| ESC | — | Bezpieczne przerwanie i zamknięcie |

## Status projektu (zajęcia 1–2)
* Działająca proceduralna scena leśnej polany z trzema planami głębi.
* Tryb BIOPAC domyślnie ustawiony na `OFF`.
* Kolejny etap (zajęcia 3): pełna 5-minutowa sekwencja prowadzenia uwagi komunikatami 3D.
