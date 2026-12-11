# Fala w drewnie / Wave in Wood

Scena kinetyczna do WorldViz Vizard 8, inspirowana rzeźbą *Tireless Dancer* (2023) Jakoba Grosse-Ophoffa (@ja.ko.mo). Drewniana figura w ramie wykonuje falę od barków do dłoni. Widać, jak obracają się koła i poruszają cięgna. To samodzielna interpretacja: własna geometria oraz animacja oparta na jednej fazie, a nie symulacja mechanizmu oryginału. Nie użyto zdjęć, modeli ani innych zasobów autora.

## Co się zmieniło

Głowa, barki, szyja i ramiona mają osobno wyrzeźbione profile, a dłonie wygięte palce i kciuk. Rysy twarzy, w tym nos, oczodoły i usta, są częścią jednej siatki, podobnie jak delikatne ślady obróbki. Mechanizm i fazy ruchu ramion zostały zachowane. Klawisz **F** przełącza między widokiem całości a zbliżeniem na twarz.

## Uruchomienie

Windows + WorldViz Vizard 8. Otwórz `main.py` w Vizardzie i naciśnij **F5**. Scena startuje na monitorze. Nie wymaga gogli ani dodatkowych bibliotek. Postać jest proceduralna; wbudowana galeria ładuje się z instalacji Vizard albo z lokalnej kopii.

| Klawisz | Działanie |
| --- | --- |
| Spacja | Wstrzymaj lub wznów ruch rzeźby |
| Lewo / prawo | Obejdź rzeźbę i obejrzyj cięgna z boku |
| Góra / dół | Zbliż lub oddal kamerę |
| 1 / 2 / 3 | Tempo 0,5× / 1× / 1,5× |
| F | Zbliż się do twarzy / wróć do całości |
| Home | Przywróć ustawienie kamery |
| R | Zacznij od początku, przywróć kamerę i tempo |
| Esc | Wyjdź |

### Model galerii

`gallery.osgb` nie jest dołączony do repozytorium. Skrypt szuka go najpierw pod ścieżkami względem `main.py`: `VizardEnvironments/worldviz_builtin/gallery.osgb`, we wspólnym katalogu `VizardEnvironments` w repozytorium, w katalogu środowisk przykładu `art_portal` oraz w `assets/gallery.osgb` lub obok skryptu. Następnie sprawdza bibliotekę zasobów i instalację Vizard. Zostaw pliki modelu i jego tekstury w oryginalnym układzie. Gdy nie uda się załadować modelu, skrypt wyświetli prostą salę zastępczą i napisze powód w konsoli. Domyślna pozycja cokołu w modelu WorldViz jest ustawiona przez `GALLERY_ANCHOR`.

**Weryfikacja:** składnia Pythona i test logiki animacji z atrapami API Vizard, w tym długości segmentów, ciągłość pętli, pauza, tempo i reset, siatki rzeźby oraz trzy ścieżki ładowania galerii (lokalna, wbudowana i sala zastępcza). Renderowanie i sterowanie w środowisku Vizard na Windows wymagają testu na komputerze.

**Inspiracja:** [portfolio Jakoba Grosse-Ophoffa](https://www.jakobgrosseophoff.com/kinetic-sculptures/) · [opis i fotografie Tireless Dancer, s. 3](https://www.jakobgrosseophoff.com/wp-content/uploads/2025/05/Catalog-for-auction-by-Jakob-Grosse-Ophoff.pdf#page=3). Kod przykładu: GPL-3.0-only.

## English summary

Procedural kinetic sculpture with a slow ripple through articulated wooden arms and an exposed animated drive. Inspired by *Tireless Dancer* by Jakob Grosse-Ophoff; no original assets were used. Open `main.py` in Vizard 8 and press **F5**. Arrow keys orbit and zoom, Space pauses, 1–3 change speed, F toggles a face close-up, Home restores the view, R resets, Esc exits.
