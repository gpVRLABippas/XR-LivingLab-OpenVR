[Wersja angielska](../en/README.md)

# Strumień w korytarzu łuków

## Autorstwo i cytowanie
- Autorzy: s35222
- Rok powstania: 2026
- Tytuł projektu: Strumień w korytarzu łuków
- Adres oryginalnego projektu: https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/pl/s35222
- Licencja kodu: GPL-3.0
- Preferowany sposób cytowania: s35222 (2026). *Strumień w korytarzu łuków* [Doświadczenie VR, wersja robocza 0.1]. XR Living Lab, IP PAN. https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/tree/main/experiences/students/pl/s35222
- Informacja o wkładzie własnym i wykorzystanych wcześniejszych pracach: techniczną bazą kodu jest przykład `examples/leaves_on_stream` z repozytorium XR-LivingLab-OpenVR; oryginalne oznaczenia autorstwa i licencji tego kodu są zachowane. Wkład własny (w trakcie realizacji): koncepcja doświadczenia i przebieg ćwiczenia, scena 3D modelowana w Blenderze, animacja płynącej wody w Vizardzie, autorska muzyka i kompozycja dźwiękowa.

Autorzy zachowują prawa autorskie do własnego wkładu. Zobacz [zasady współpracy i autorstwa](https://github.com/gpVRLABippas/XR-LivingLab-OpenVR/blob/main/pl/ZASADY_WSPOLPRACY.md).

## Cel i mechanizm psychologiczny
Celem jest wyciszenie i trening uważności. Ćwiczenie łączy dwie praktyki z nurtu MBCT:
- **uważną obserwację** – uczestnik spokojnie przygląda się płynącej wodzie, grze światła i otoczeniu;
- **uważne słuchanie** – uczestnik kieruje uwagę na dźwięki: szum wody, muzykę i pojedyncze dźwięki pojawiające się w przestrzeni, zauważając, jak się pojawiają, trwają i cichną.

Mechanizmem jest regulacja uwagi i decentracja: uczestnik ćwiczy kierowanie uwagi na bieżące doznania zmysłowe, zauważanie momentów, gdy uwaga odpływa w myśli, i łagodne, nieoceniające wracanie do tego, co widzi i słyszy. Ogranicza to automatyczne zamartwianie się i ruminację.

## Źródła naukowe
- Segal, Z. V., Williams, J. M. G., & Teasdale, J. D. (2013). *Mindfulness-Based Cognitive Therapy for Depression* (2nd ed.). Guilford Press.
- Kabat-Zinn, J. (1990). *Full Catastrophe Living: Using the Wisdom of Your Body and Mind to Face Stress, Pain, and Illness*. Delacorte.

(Lista robocza – do uzupełnienia.)

## Element artystyczny i jego funkcja
Uczestnik stoi nad strumieniem płynącym przez korytarz kolumn i łuków porośniętych roślinnością. Scena jest obiektem uważnej obserwacji: płynąca woda, światło i architektura dają naturalny, spokojny punkt skupienia wzroku. Autorska muzyka i przestrzenne dźwięki są obiektem uważnego słuchania – kompozycja jest zaprojektowana tak, aby kolejne warstwy dźwięku pojawiały się i wygasały, wspierając ćwiczenie zauważania i odpuszczania.

## Procedura i czas trwania
Planowany czas: ok. 5 minut. Etapy:
1. Wprowadzenie – krótka instrukcja i chwila na rozejrzenie się po scenie.
2. Ćwiczenie, część 1 – uważna obserwacja płynącej wody i otoczenia.
3. Ćwiczenie, część 2 – uważne słuchanie szumu wody i muzyki.
4. Zakończenie – krótkie podsumowanie i możliwość wyjścia.

Uczestnik pozostaje w jednym miejscu i jedynie rozgląda się (brak przemieszczania się). Na obecnym etapie działa przykład bazowy; własna scena, dźwięk i pełny przebieg są w przygotowaniu.

## Sterowanie w trybie desktop i VR
Planowane sterowanie (obecnie działa sterowanie przykładu bazowego, które zostanie dostosowane):

| Desktop | Kontroler Quest | Akcja |
|---|---|---|
| ENTER | A | Start |
| P | B | Pauza / wznowienie |
| R | – | Ponowne uruchomienie |
| Strzałki, HOME | Ruch głowy | Rozglądanie się, reset widoku |
| ESC | – | Wyjście |

## Instalacja, wersja Vizarda i zależności
- Vizard 8 (Windows); testowano na Vizard 8 Free.
- Uruchomienie: otwórz `main.py` w Vizardzie i naciśnij F5, wybierz tryb Desktop lub VR (OpenXR).
- VR: Meta Quest 3 przez Meta Horizon Link (kabel lub Air Link).
- Wszystkie zasoby wczytywane są ścieżkami względnymi z katalogu projektu.

## Hipoteza dotycząca EDA i HRV
W porównaniu z pomiarem spoczynkowym przed ćwiczeniem oczekiwany jest spadek aktywności elektrodermalnej (mniej reakcji skórnych, niższy poziom przewodnictwa) oraz wzrost zmienności rytmu zatokowego (HRV) w trakcie i po ćwiczeniu, jako wskaźniki obniżenia pobudzenia i większej aktywności przywspółczulnej.

## Testy i sprzęt
- Desktop: TESTOWANO – przykład bazowy uruchamia się jako `main.py` (Vizard 8 Free, Windows)
- VR: NIE TESTOWANO
- BIOPAC: NIE TESTOWANO

## Bezpieczeństwo i ograniczenia
- Brak ruchu kamery i przemieszczania się, aby ograniczyć ryzyko choroby symulatorowej.
- Doświadczenie można w każdej chwili wstrzymać (P / B) lub zakończyć (ESC).
- Unikanie migających świateł i gwałtownych zmian jasności oraz głośności.
- Ćwiczenie może wywoływać trudne myśli lub emocje; uczestnik może przerwać je bez podawania powodu.

## Zasoby i autorstwo
Zobacz LICENCJE_ZASOBOW.md.

## Licencja
GPL-3.0 dla kodu źródłowego, z zastrzeżeniem sprawdzenia zgodności z licencją środowiska wykonawczego.

Prototyp badawczy, nie zwalidowana interwencja kliniczna.
