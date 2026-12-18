[Wersja angielska](../en/README.md)

# Leśna galeria

## Autorstwo i cytowanie
- Autorzy: Jakub Bar (s35804)
- Rok powstania: 2026
- Tytuł projektu: Leśna galeria
- Adres oryginalnego projektu: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/s35804
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: Jakub Bar (2026). *Leśna galeria* [Doświadczenie VR, wersja beta 0.3]. XR Living Lab, IP PAN. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR
- Informacja o wkładzie własnym i wykorzystanych wcześniejszych pracach: projekt powstał na podstawie przykładu [Liście na strumieniu – alfa 0.1](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/examples/leaves_on_stream) (XR Living Lab, IP PAN), z którego pochodzą: scena proceduralna (las, strumień, liście), wybór trybu Desktop/VR, obsługa kontrolera i tablica z tekstem. Stopka znaczników BIOPAC pochodzi z [szablonu](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/template). Wkład własny: chodzenie i rozglądanie myszą, polana z granicami obszaru, wystawa trzech obrazów z zasłonami, strzałka i krąg prowadzące do obrazu, tabliczki ze wskazówkami, dźwięki, pełny przebieg ćwiczenia, pauza, restart i znaczniki zdarzeń; obrazy i dźwięki wygenerowane proceduralnie (zob. [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md)). Przy pisaniu kodu, generowaniu zasobów i dokumentacji korzystano z pomocy asystenta AI (Claude, Anthropic).

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Koncepcja i scenariusz
Uczestnik stoi na brzegu leśnego strumienia. Słychać wodę i ptaki. Obok, na polanie, stoją trzy obrazy przyrody, zasłonięte płóciennymi zasłonami. Uczestnik podchodzi kolejno do każdego z nich i przez minutę uważnie go ogląda, prowadzony krótkimi wskazówkami na tabliczce pod obrazem. Dzwonek oznacza koniec minuty. Na zakończenie odsłania się cała wystawa, a uczestnik zastanawia się, jaki szczegół zapamiętał. Drugi brzeg strumienia jest tylko widokiem; obszar chodzenia ograniczono do polany.

**Co uczestnik widzi i robi:**
| Etap | Co widzi | Co robi |
|---|---|---|
| Wprowadzenie | tablicę z instrukcją na brzegu | czyta, naciska ENTER/A |
| Rozejrzenie się | las, strumień, polanę z zasłoniętymi obrazami | rozgląda się, słucha |
| Dojście | złotą strzałkę nad obrazem, jasny krąg na ziemi, uchyloną zasłonę | podchodzi i staje w kręgu |
| Minuta z obrazem | odsłonięty obraz i zmieniające się wskazówki | ogląda; gdy uwaga odpłynie – wraca do obrazu |
| Zakończenie | całą odsłoniętą wystawę i pytanie o zapamiętany szczegół | ogląda, kończy (ESC) lub zaczyna od nowa (R) |

- Środowisko: własne, nawiązujące do propozycji nr 4 „Wystawa na leśnej polanie” z [katalogu pomysłów](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/pomysly_na_srodowiska.md).
- Ćwiczenie: nr 1 **„Jedna minuta z dziełem”** z [katalogu CBT i MBCT](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/katalog_cwiczen_psychologicznych.md).

## Cel i mechanizm psychologiczny
**Cel:** obniżenie napięcia i stresu oraz trening uważnej, nieoceniającej uwagi.

**Mechanizm (inspiracja MBCT):**
1. *Uważna obserwacja.* Uczestnik ogląda dzieło i zauważa szczegóły: kolor, linię, kształt.
2. *Zauważanie ocen bez podążania za nimi.* Wskazówki przypominają, że nie trzeba oceniać ani nazywać tego, co się widzi; automatyczne oceny można zauważyć i odpuścić (decentracja).
3. *Łagodny powrót uwagi.* Gdy uwaga odpłynie, uczestnik bez krytyki wraca do obrazu.
4. *Środowisko regenerujące.* Las, woda i śpiew ptaków wspierają odpoczynek uwagi i redukcję stresu.

Zasłony, strzałka i dzwonek porządkują uwagę: w danej chwili odsłonięty jest tylko jeden obraz, a dzwonek wyraźnie zamyka każdą minutę, więc uczestnik nie musi pilnować czasu.

## Źródła naukowe
- Segal, Z. V., Williams, J. M. G., Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Kaplan, S. (1995). The restorative benefits of nature: Toward an integrative framework. *Journal of Environmental Psychology, 15*(3), 169–182.
- Ulrich, R. S., Simons, R. F., Losito, B. D., Fiorito, E., Miles, M. A., Zelson, M. (1991). Stress recovery during exposure to natural and urban environments. *Journal of Environmental Psychology, 11*(3), 201–230.
- Mastandrea, S., Maricchiolo, F., Carrus, G., Giovannelli, I., Giuliani, V., Berardi, D. (2019). Visits to figurative art museums may lower blood pressure and stress. *Arts & Health, 11*(2), 123–132.

## Element artystyczny i jego funkcja
Trzy obrazy przyrody (1600 × 1200 px, w VR 1,6 × 1,2 m) w drewnianych ramach:
1. **Świt nad jeziorem** – mgła, góry, dwa łabędzie na wodzie.
2. **Leśna ścieżka** – promienie słońca między drzewami, sarna na ścieżce.
3. **Łąka z kwiatami** – kolorowe plamy kwiatów, motyle.

Obrazy są **materiałem ćwiczenia, a nie tłem**: każdy jest kotwicą uwagi na jedną minutę. Wskazówki pod obrazem kierują uwagę na konkretne cechy dzieła (kolor, linia, przenikanie się barw) i zachęcają do patrzenia bez oceniania. Uchylona zasłona przyciąga wzrok z daleka, a pełne odsłonięcie rozpoczyna minutę. Na końcu cała wystawa odsłania się jednocześnie jako podsumowanie.

## Procedura i czas trwania
Sesja trwa ok. **4 minuty** (maksymalnie ok. 4 min 25 s) od naciśnięcia ENTER, plus czas na przeczytanie instrukcji.

| Etap | Czas | Zdarzenia |
|---|---|---|
| Wprowadzenie | do naciśnięcia ENTER/A | tablica z instrukcją |
| Rozejrzenie się | 15 s | „Rozejrzyj się po polanie…” |
| Dojście do obrazu 1 | do 15 s | strzałka, krąg, uchylona zasłona; po 15 s obraz odsłania się sam |
| Minuta z obrazem 1 | 60 s | 3 wskazówki co 20 s, na końcu dzwonek i zasłonięcie |
| Dojście i minuta – obraz 2 | do 15 s + 60 s | jw. |
| Dojście i minuta – obraz 3 | do 15 s + 60 s | jw. |
| Zakończenie | 25 s | odsłonięcie wszystkich obrazów, pytanie o zapamiętany szczegół |
| Koniec | – | „Dziękuję za ten spacer. R – od nowa, ESC – wyjście” |

Czasy są ustawione jako stałe na początku `main.py` (`ORIENT_SECONDS`, `WALK_TIMEOUT`, `VIEW_SECONDS`, `ENDING_SECONDS`). `TIME_SPEED = 3.0` przyspiesza cały przebieg do testów; w badaniu musi być `1.0`.

## Sterowanie w trybie desktop i VR
| Desktop | Kontroler Quest | Działanie |
|---|---|---|
| ENTER | A | rozpoczęcie ćwiczenia |
| W / S, A / D | – | chodzenie do przodu/tyłu, krok w bok |
| strzałki lub lewy przycisk myszy + przeciągnięcie | śledzenie głowy | rozglądanie się |
| P | B | pauza / wznowienie (napis PAUZA, wyciszenie lasu) |
| R | – | przerwanie i powrót do stanu początkowego |
| SPACJA | prawy spust | znacznik testowy (3) |
| H | – | ukrycie/pokazanie napisów |
| HOME | – | powrót na miejsce startu |
| ESC | – | wyjście (z wysłaniem znacznika przerwania) |

## Znaczniki zdarzeń (BIOPAC)
Tryb ustawia się w `main.py` (`MARKER_MODE = 'OFF'`, `'TTL'` lub `'NDT'`). W trybie OFF znaczniki pojawiają się tylko w konsoli, bez sprzętu. Kod wysyłania pochodzi ze stopki [szablonu](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/template/main.py); zob. [protokół BIOPAC](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/docs/pl/protokol_biopac.md).

| Kod | Nazwa | Zdarzenie |
|---|---|---|
| 1 | START | początek ćwiczenia (ENTER/A) |
| 2 | END | ukończenie całego przebiegu |
| 3 | TEST | znacznik testowy (SPACJA/spust) |
| 4 | ABORT | przerwanie w trakcie (R lub ESC, zamknięcie okna) |
| 5 | RESET | powrót do stanu początkowego (R) |
| 6 | PAUSE | włączenie pauzy |
| 7 | RESUME | wyłączenie pauzy |
| 11 / 12 / 13 | OBRAZ_n_START | odsłonięcie obrazu 1 / 2 / 3 – początek minuty |
| 21 / 22 / 23 | OBRAZ_n_KONIEC | dzwonek po minucie z obrazem 1 / 2 / 3 |

Kody 11–13 i 21–23 wyznaczają okna analizy dla hipotezy; 6 i 7 pozwalają wyłączyć z analizy czas pauzy.

## Instalacja, wersja Vizarda i zależności
WorldViz Vizard 8 (Windows). Otwórz `main.py` w Vizardzie, naciśnij F5 i wybierz Desktop lub VR (OpenXR). Wymagane pliki: `art/` (3 obrazy JPG) i `audio/` (2 pliki WAV); ścieżki są względne do `main.py`. Brak zewnętrznych bibliotek. Darmowa wersja Vizarda zamyka program po 5 minutach od uruchomienia – należy rozpocząć ćwiczenie bez zbędnej zwłoki.

## Hipoteza dotycząca EDA i HRV
W porównaniu z pięciominutowym pomiarem spoczynkowym przed sesją oczekujemy, że w trakcie minut uważnego oglądania obrazów (między znacznikami 11–21, 12–22, 13–23) przewodnictwo skóry (SCL, EDA) będzie niższe, a zmienność rytmu serca (RMSSD, HRV) wyższa, z możliwym pogłębieniem efektu w kolejnych minutach. Hipoteza robocza, niezweryfikowana; zmiany EDA i HRV nie dowodzą poprawy dobrostanu.

## Testy i sprzęt
- Desktop: TESTOWANO (2026-12-18, Windows, Vizard 8): pełny przebieg w tempie normalnym i przyspieszonym (`TIME_SPEED = 3.0`); poprawna kolejność i odstępy znaczników 1, 11/21, 12/22, 13/23, 2; pauza (6/7), restart po zakończeniu (5), przerwanie w trakcie (4 + 5), wyjście ESC w trakcie (4), znacznik testowy (3).
- VR: NIE TESTOWANO
- BIOPAC: NIE TESTOWANO (tryb OFF, znaczniki tylko w konsoli)

## Bezpieczeństwo i ograniczenia
- Brak wymuszonego ruchu kamery: uczestnik porusza się sam, w spokojnym tempie, w ograniczonym obszarze polany.
- Sesję można w każdej chwili zatrzymać (P), przerwać i zacząć od nowa (R) lub zakończyć (ESC).
- Bodźce są łagodne: cichy szum lasu, miękki dzwonek, powolne animacje.
- Aplikacja nie zapisuje żadnych danych uczestnika.
- Znane ograniczenia wersji beta:
  - w goglach nie ma jeszcze przemieszczania się (chodzenie działa tylko na monitorze), a start w VR jest w miejscu z przykładu bazowego – do zrobienia przed zajęciami 4 (chodzenie gałką kontrolera w spokojnym tempie, start na brzegu);
  - czytelność napisów w goglach nie została sprawdzona;
  - tabliczka ze wskazówkami jest pod obrazem – na monitorze może wymagać lekkiego spojrzenia w dół;
  - dźwięki są syntezowane i prostsze od nagrań terenowych.

## Zasoby i autorstwo
Zobacz [LICENCJE_ZASOBOW.md](LICENCJE_ZASOBOW.md).

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego. Zasoby (obrazy, dźwięki): CC0 1.0.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.
