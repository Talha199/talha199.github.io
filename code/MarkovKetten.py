import numpy as np
import random
import matplotlib.pyplot as plt
import sys
import time

#Einstellung für die Ausgabe von Numpy-Arrays
#linewidth: Maximale Anzahl von Zeichen pro Zeile
#precision: Anzahl der Nachkommastellen
#suppress: wissenschaftliche Notation für kleine Zahlen
#floatmode: Nachkommastellen immer anzeigen, auch wenn sie 0 sind

np.set_printoptions(linewidth=200,precision=3,suppress=True,floatmode='fixed',threshold=np.inf)
random.seed(42) #Setzen des Zufallsgenerators auf einen festen Wert für Reproduzierbarkeit
np.random.seed(42) #Setzen des Zufallsgenerators von Numpy auf einen festen Wert für Reproduzierbarkeit
#Liste von 100 beliebten Webseiten, nur als Beispiel, um die Markov-Kette zu visualisieren.

webseiteNamen = np.array([
    "google.com", "yahoo.com", "elo-worms.de", "twitter.com", "instagram.com","baidu.com", "wikipedia.org", "yandex.ru", "talha.com", "amazon.com","reddit.com", "netflix.com", "linkedin.com", "pinterest.com", "microsoft.com","live.com", "tumblr.com", "bing.com", "ebay.com", "office.com","whatsapp.com", "apple.com", "cnn.com", "nytimes.com", "imgur.com","stackoverflow.com", "github.com", "twitch.tv", "vimeo.com", "dailymotion.com","ok.ru", "mail.ru", "zoom.us", "discord.com", "dropbox.com","adobe.com", "bbc.com", "alibaba.com", "aliexpress.com", "walmart.com","target.com", "bestbuy.com", "homedepot.com", "lowes.com", "etsy.com","paypal.com", "chase.com", "wellsfargo.com", "bankofamerica.com", "capitalone.com","imdb.com", "rottentomatoes.com", "espn.com", "bleacherreport.com", "forbes.com","businessinsider.com", "techcrunch.com", "theverge.com", "wired.com", "arstechnica.com","cnet.com", "zdnet.com", "pcmag.com", "tomsguide.com", "howtogeek.com","webmd.com", "mayoclinic.org", "healthline.com", "medicalnewstoday.com", "verywellhealth.com","weather.com", "accuweather.com", "nationalgeographic.com", "history.com", "britannica.com","quora.com", "medium.com", "scribd.com", "slideshare.net", "issuu.com","fandom.com", "gamepedia.com", "ign.com", "gamespot.com", "metacritic.com","spotify.com", "soundcloud.com", "bandcamp.com", "pandora.com", "deezer.com","tidal.com", "amazonmusic.com", "applemusic.com", "youtubemusic.com", "twitch.tv","patreon.com", "kickstarter.com", "indiegogo.com", "gofundme.com", "change.org","wordpress.com", "blogger.com", "wix.com", "weebly.com", "squarespace.com","godaddy.com", "namecheap.com", "bluehost.com", "hostgator.com", "dreamhost.com","nytimes.com", "wsj.com", "washingtonpost.com", "usatoday.com", "theguardian.com","dailymail.co.uk", "thesun.co.uk", "mirror.co.uk", "bbc.co.uk", "sky.com","foxnews.com", "nbcnews.com", "abcnews.go.com", "cbsnews.com", "msnbc.com","huffpost.com", "buzzfeed.com", "vice.com", "vox.com", "politico.com","reuters.com", "bloomberg.com", "ft.com", "economist.com", "newyorker.com","time.com", "newsweek.com", "usnews.com", "pewresearch.org", "gallup.com","snopes.com", "factcheck.org", "politifact.com", "opensecrets.org", "propublica.org"
])

#Funktion zur Generierung von MatrixZeilen
#Eine MatrixZeile repräsentiert die Wahrscheinlichkeit, von einer bestimmten Webseite
#zu einer anderen zu wechseln.

#Webseiten: Gesamtzahl der Webseiten
#HubStaerke: Gewichtung der Hub-Seiten (je größer, desto mehr Wahrscheinlichkeit in die Hub-Seiten zu wechseln)
#HubSeiten: Anzahl der Hub-Seiten
#anzahlLinks: Anzahl der Links, die von der aktuellen Webseite ausgehend gesetzt werden 
#(optional, wenn None, wird eine zufällige Anzahl generiert)

def Zufallig_Reise(Webseiten, HubStaerke, HubSeiten, anzahlLinks=None):
    
    #erlaubteIndizes: Indizes der Webseiten, die keine Hub-Seiten sind (die "normalen" Seiten).
    #In unserem Modell werden zusätzliche zufällige Links ausschließlich auf normale Seiten
    #gesetzt, da die  Übergangswahrscheinlichkeit zur Hub-Seiten bereits über den festen Hub-Anteil berücksichtigt werden.

    erlaubteIndizes = np.arange(HubSeiten, Webseiten)

    #max_erlaubte_Indizes: Maximale Anzahl von Links, die gesetzt werden können, basierend auf der Anzahl der erlaubten Indizes
    max_erlaubte_Indizes = len(erlaubteIndizes)

    #Wenn anzahlLinks nicht angegeben ist, generiere eine zufällige Anzahl von Links zwischen 1 und max_erlaubte_Indizes.
    if anzahlLinks is None:
        anzahlLinks = random.randint(1, max_erlaubte_Indizes)

    #Wenn anzahlLinks größer als max_erlaubte_Indizes ist, setze sie auf max_erlaubte_Indizes, um sicherzustellen, 
    #dass nicht mehr Links gesetzt werden, als es erlaubte Indizes gibt.

    elif anzahlLinks > max_erlaubte_Indizes:
        anzahlLinks = max_erlaubte_Indizes

    #MatrixZeile: Ein Array, das die Wahrscheinlichkeiten für den Wechsel von der 
    #aktuellen Webseite zu allen anderen Webseiten repräsentiert.
    #Zuerst wird es mit Nullen gefüllt

    MatrixZeile = np.zeros(Webseiten)

    #Die ersten HubSeiten Einträge in MatrixZeile werden mit der Wahrscheinlichkeit gefüllt, 
    #die durch HubStaerke geteilt durch die Anzahl der Hub-Seiten definiert ist.

    MatrixZeile[0:HubSeiten] = HubStaerke/HubSeiten
    
    #Die Wahrscheinlichkeit, die an den anderen erlaubten Indizes verteilt wird, 
    #wird berechnet, indem die HubStaerke von 1 subtrahiert und durch die Anzahl der Links geteilt wird.
    #Denn die Summe aller Wahrscheinlichkeiten in MatrixZeile muss 1 ergeben (stochastischer Matrix)

    restWahrscheinlichkeit = (1.0 - (HubStaerke)) / anzahlLinks

    #Die zufälligen Indizes, an denen die restliche Wahrscheinlichkeit verteilt wird, 
    #werden aus den erlaubten Indizes ausgewählt.
    #Die Anzahl der zufälligen Indizes entspricht der Anzahl der Links, die gesetzt werden sollen.
    #replace=False stellt sicher, dass keine doppelten Indizes ausgewählt werden, was bedeutet, 
    #dass die Wahrscheinlichkeit nicht auf dieselbe Webseite mehrmals verteilt wird.

    zufälligeIndizes = np.random.choice(erlaubteIndizes, anzahlLinks, replace=False)

    #Die restliche Wahrscheinlichkeit wird gleichmäßig auf die ausgewählten zufälligen Indizes verteilt.

    MatrixZeile[zufälligeIndizes] = restWahrscheinlichkeit

    return MatrixZeile

#Funktion zur Generierung von MatrixZeilen für bestimmte Reisen
#bestimmt heißt, dass eine bestimmte Webseite einer bestimmten Wahrscheinlichkeit zugeordnet wird, während die restlichen Webseiten 1-bestimmte Wahrscheinlichkeit zugeteilt bekommen.

def Gewichtete_Reise(Webseiten, WahrscheinlichkeitDerWebseite, HubStaerke, HubSeiten, GewichteteWebseite):
    # Diese eine Zeile verhindert, dass die Summe aus gewichteter Seite und Hubs über 1 hinausgeht:
    HubStaerke = min(HubStaerke, 1.0 - WahrscheinlichkeitDerWebseite)
    #Die restliche Wahrscheinlichkeit, die auf die anderen Webseiten verteilt wird, wird berechnet, 
    #indem die Wahrscheinlichkeit der gewichteten Webseite und die Hub-Stärke von 1 subtrahiert und durch die Anzahl der verbleibenden Webseiten (Webseiten - bestimmteWebseite(1) - HubSeiten) geteilt wird.
    restWahrscheinlichkeit = (1.0 - WahrscheinlichkeitDerWebseite - (HubStaerke)) / (Webseiten - 1 - HubSeiten)
    #Die MatrixZeile wird mit der restlichen Wahrscheinlichkeit gefüllt.
    MatrixZeile = np.full(Webseiten, restWahrscheinlichkeit)
    #Die HubSeiten Einträge in MatrixZeile werden mit der Wahrscheinlichkeit gefüllt, die durch HubStaerke geteilt durch die Anzahl der Hub-Seiten definiert ist.
    MatrixZeile[0:HubSeiten] = HubStaerke/HubSeiten 
    #Die gewichtete Webseite erhält die Wahrscheinlichkeit, die durch WahrscheinlichkeitDerWebseite definiert ist.
    MatrixZeile[GewichteteWebseite] = WahrscheinlichkeitDerWebseite          

    return MatrixZeile

#Funktion zur Generierung von MatrixZeilen für bestimmte Reisen
#bestimmt heißt, dass eine bestimmte Bereich von Webseiten Wahrscheinlichkeiten zugeordnet bekommen.
#Der Rest der Webseiten haben 0 Wahrscheinlichkeit

def Bestimmte_Reise(Webseiten, AngangsWebseite, EndeWebseite,HubSeiten,Hubstaerke):

    #Die MatrixZeile wird mit Nullen gefüllt.
    MatrixZeile = np.zeros(Webseiten)
    #Hubseiten erhalten die Wahrscheinlichkeit, die durch Hubstaerke*0.1 geteilt durch die Anzahl der Hub-Seiten definiert ist. (wird nur für HubSeiten benutzt)
    MatrixZeile[0:HubSeiten] = 0.1*Hubstaerke/HubSeiten
    #Die Webseiten zwischen den Indizes i und j erhalten die Wahrscheinlichkeit 1 gleichmäßig verteilt.
    MatrixZeile[AngangsWebseite:EndeWebseite] = (1-(0.1*Hubstaerke)) / (EndeWebseite - AngangsWebseite)

    return MatrixZeile

#Funktion zur Generierung der Übergangsmatrix A und des Anfangsvektors R für die Markov-Kette.
#Die Matrix A ist noch nicht modifiziert, um sicherzustellen, dass sie stochastisch ist und konvergiert.

#Webseiten: Gesamtzahl der Webseiten
#HubSeiten: Anzahl der Hub-Seiten
#HubStaerke: Gewichtung der Hub-Seiten (je größer, desto mehr Wahrscheinlichkeit in die Hub-Seiten zu wechseln)
#RandSeiten: Anzahl der Rand-Seiten Seiten die sich nur gegenseitig verlinken
#DanglingSeiten: Anzahl der Dangling-Seiten Seiten die keine Links zu anderen Seiten haben

def Markov(Webseiten,HubSeiten,HubStaerke,RandSeiten,DanglingSeiten):

  #Die Anzahl der Rand-Seiten wird um 1 erhöht, um die korrekte Anzahl an Webseiten zu berücksichtigen. (Zugangsseite zu den Rand-Seiten)
  #(Korrektur zur Einfachheit für die Nutzer)
  RandSeiten = RandSeiten+1
  #Der Anfangsvektor R (Ranking) wird mit gleichmäßigen Rankings für alle Webseiten erstellt, 
  #was bedeutet, dass jede Webseite anfangs die gleiche Wahrscheinlichkeit hat, besucht zu werden. 
  #Die Summe aller Einträge in R ergibt 1, was sicherstellt, dass es stochastisch ist.
  R = np.ones(Webseiten)/Webseiten
  #Die Übergangsmatrix A wird mit Nullen initialisiert. 
  #Sie hat die Dimension (Webseiten x Webseiten), 
  #wobei jede Zeile die Wahrscheinlichkeiten für den Wechsel von einer bestimmten Webseite zu allen anderen Webseiten repräsentiert.
  A = np.zeros((Webseiten, Webseiten))


    #Alle Webseiten bekommen zunächst eine zufällige Reise zugewiesen, 
    #wobei die Wahrscheinlichkeit, zu den Hub-Seiten zu wechseln, durch HubStaerke bestimmt wird.
  for i in range(0,Webseiten):
      #ZufalligHubstaerke wird berechnet, indem die Hub-Stärke mit einer zufälligen Zahl zwischen 0.8 und 1 multipliziert wird. 
      #Dies ermöglicht es, dass die Wahrscheinlichkeit, zu den Hub-Seiten zu wechseln, für jede Webseite unterschiedlich ist, 
      #was zu einer realistischeren Simulation führt.
      ZufalligHubstaerke = HubStaerke * random.uniform(0.8, 1.0)
      A[i] = Zufallig_Reise(Webseiten,ZufalligHubstaerke,HubSeiten,anzahlLinks=None)
    #Die ersten HubSeiten Webseiten werden mit einer zufälligen Reise zugewiesen. 
    #Dies stellt sicher, dass die Hub-Seiten selbst auch Links zu anderen Seiten haben, was realistisch ist, 
    #da Hub-Seiten oft auch als Ausgangspunkt für Links dienen.
  for i in range(0,HubSeiten):
    #ZufalligHubstaerke wird berechnet, indem die Hub-Stärke mit einer zufälligen Zahl zwischen 0 und 1 multipliziert und durch 10 geteilt wird. 
    #Dies ermöglicht es, dass die Wahrscheinlichkeit, zu den Hub-Seiten zu wechseln, 
    #für die Hub-Seiten selbst geringer ist als für die anderen Seiten, was realistisch ist, 
    #da Hub-Seiten oft mehr eingehende Links haben als ausgehende Links.
    ZufalligHubstaerke = HubStaerke * random.uniform(0.8, 1.0) / 10
    A[i] = Zufallig_Reise(Webseiten,ZufalligHubstaerke,HubSeiten,Webseiten)
    #Wenn die RandSeiten größer als 1 ist, werden die Randseiten erstellt.
  if RandSeiten > 1:
    ZufalligHubstaerke = HubStaerke * random.uniform(0.8, 1.0)
    #Die Seite die Zugang zu den RandSeiten hat, bekommt eine gewichtete Reise zugewiesen.
    A[HubSeiten] = Gewichtete_Reise(Webseiten,0.5,ZufalligHubstaerke,HubSeiten,HubSeiten+1)
    #Die RandSeiten bekommen eine bestimmte Reise zugewiesen, 
    #die fast nur Links zu den anderen RandSeiten und ein wenig zur Hubseiten enthält (insgesamt 0.1). 
    #Dies stellt sicher, dass die Rand-Seiten sich gegenseitig verlinken.
    for i in range(HubSeiten+1,HubSeiten+RandSeiten):
        A[i] = Bestimmte_Reise(Webseiten,HubSeiten+1,HubSeiten+RandSeiten,HubSeiten,ZufalligHubstaerke)

    #Die Dangling-Seiten bekommen Zeilen mit Nullen zugewiesen, was bedeutet, dass sie keine Links zu anderen Seiten haben.
  for i in range(HubSeiten+RandSeiten,HubSeiten+RandSeiten+DanglingSeiten):
      A[i] = np.zeros(Webseiten)

    #Die Restliche Seiten haben somit ihre ursprüngliche zufällige Reise zugewiesen bekommen, die bereits in der ersten Schleife erstellt wurde.

  return A,R

#Dieses Part ist für die Modifizierung der Übergangsmatrix A.

#Die Funktion findeNullzeilen überprüft die Übergangsmatrix A auf Zeilen, 
#die nur Nullen enthalten, was bedeutet, dass diese Seiten keine Links zu anderen Seiten haben (Dangling-Nodes).

def findeNullzeilen(A):

    Ergebnis = []
    #Die Funktion iteriert über jede Zeile der Matrix A und überprüft, ob alle Einträge in der Zeile gleich Null sind. 
    #Wenn dies der Fall ist, wird der Index der Zeile (die Seite) zur Ergebnisliste hinzugefügt.
    for i in range(len(A)):
        Zeile = A[i]
        if np.all(Zeile == 0):
            Ergebnis.append(i)
    
    return Ergebnis

def Markovisieren(A,Dämpfungsfaktor):
  S = A.copy()
    #Dämpfungsfaktor d: Ein Wert zwischen 0 und 1, der die Wahrscheinlichkeit angibt, 
    #dass der Surfer einem Link folgt, anstatt zufällig zu einer anderen Seite zu springen.

    #Die Nullzeilen der S werden gefunden
  nullZeilen = findeNullzeilen(S)
  #Die Nullzeilen werden mit der Wahrscheinlichkeit 1/len(S) gefüllt, 
  #was bedeutet, dass von diesen Seiten aus die Wahrscheinlichkeit zu jeder anderen Seite zu gehen gleich ist, 
  #da sie keine Links zu anderen Seiten haben

  S[nullZeilen] =  1 / len(S)

    #Die ZufallMatrix wird erstellt, die eine Matrix ist, in der jede Webseite (Zeile) die gleiche Wahrscheinlichkeit hat, zu jeder Seite zu wechseln.
    #Überall steht 1/len(S)
  ZufallMatrix = np.full((len(S),len(S)),1/len(S))
    #Die endgültige Übergangsmatrix G wird berechnet, 
    #indem die ursprüngliche Matrix S mit dem Dämpfungsfaktor multipliziert und 
    #die ZufallMatrix mit (1 - Dämpfungsfaktor) multipliziert wird und dann beide Ergebnisse addiert werden.
  return (Dämpfungsfaktor*S)+((1-Dämpfungsfaktor)*ZufallMatrix)

#Die Funktion Konvergiere berechnet die konvergierten Werte des Ranking-Vektors R, 
#indem sie iterativ die Multiplikation von R und G durchführt, 
#bis die Änderung in R kleiner als ein bestimmter Wert (1e-9) ist, was bedeutet, 
#dass R konvergiert ist.    
def Konvergiere(R, G):
    i = 0
    while True:
        R_new = R @ G #Multiplikation von R und G
        if np.linalg.norm(R_new - R, 1) > 1e-9:# L1-Norm der Differenz
            R = R_new
            i += 1
        else:
            print(f"Konvergenz erreicht nach {i} Iterationen.")
            return R_new
        if i >= 100000: #Sicherheitsabbruch, um endlose Schleifen zu vermeiden
            antwort = input("Konvergenz nicht erreicht nach 100000 Iterationen. Wollen Sie fortfahren? (ja/nein)")
            if antwort == "ja":
                return R_new
            else:
                sys.exit("Abbruch durch Nutzer.")

#Die Funktion TesteVerschiedeneWerte testet die Auswirkungen verschiedener Dämpfungsfaktoren 
#auf die konvergierten Werte des Ranking-Vektors R,
#indem sie die Markovisieren-Funktion mit verschiedenen 
#Dämpfungsfaktoren aufruft und die Ergebnisse in einem Dictionary speichert.
def TesteVerschiedeneWerte(AnfangsWerte):
   
    A,R = AnfangsWerte
    print("Unmodifizierte Übergangsmatrix A:")
    print(A)

    print("Anfangsvektor R:")
    print(R)
    
    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 0 gesetzt.
    G00 = Markovisieren(A,0)
    R_konvergiert00 = Konvergiere(R, G00)
    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 0.2 gesetzt.
    G20 = Markovisieren(A,0.2)
    R_konvergiert20 = Konvergiere(R, G20)

    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 0.4 gesetzt.
    G40 = Markovisieren(A,0.4)
    R_konvergiert40 = Konvergiere(R, G40)

    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 0.6 gesetzt.
    G60 = Markovisieren(A,0.6)
    R_konvergiert60 = Konvergiere(R, G60)

    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 0.80 gesetzt.
    G80 = Markovisieren(A,0.8)
    R_konvergiert80 = Konvergiere(R, G80)

    #Die Reale, nur auf Dangling Seiten modifizierte Übergangsmatrix S Anteil wird auf 1 gesetzt.
    G11 = Markovisieren(A,1)
    R_konvergiert11 = Konvergiere(R, G11)

    ergebnisse_dict = {"Dämpfungsfaktor 0": R_konvergiert00,
        "Dämpfungsfaktor 0.2": R_konvergiert20,
        "Dämpfungsfaktor 0.4": R_konvergiert40,
        "Dämpfungsfaktor 0.6": R_konvergiert60, 
        "Dämpfungsfaktor 0.8": R_konvergiert80,
        "Dämpfungsfaktor 1": R_konvergiert11}
    np.savez("A.npz", A) #Speichern der Übergangsmatrix A in einer .npz Datei, damit sie später geladen und visualisiert werden kann.
    np.savez("Ergebnisse.npz", **ergebnisse_dict) #Speichern der Ergebnisse in einer .npz Datei, damit sie später geladen und visualisiert werden können.
    return ergebnisse_dict

#Visualisierung der Ergebnisse in verschiedenen Diagrammen
def VisualisiereAlle(Ergebnisse):
    #Die Funktion iteriert über die Ergebnisse, die in einem Dictionary gespeichert sind, 
    #und erstellt für jeden Dämpfungsfaktor ein Balkendiagramm, 
    #das die konvergierten Werte des Ranking-Vektors R für jede Webseite zeigt.

    # Gemeinsames Maximum für einheitliche Skala
    max_wert = max(R.max() for R in Ergebnisse.values())
    for Dämpfungsfaktor, R_konvergiert in Ergebnisse.items():
        #Die Balkendiagramme werden mit den Namen der Webseiten auf 
        #der x-Achse und den konvergierten Werten von R auf der y-Achse erstellt.
        plt.figure(figsize=(10, 6))
        plt.bar(webseiteNamen[0:len(R_konvergiert)], R_konvergiert)
        plt.title(f'Konvergierte Werte für {Dämpfungsfaktor}')
        plt.xlabel('Webseiten')
        plt.ylabel('Konvergierte Werte')
        plt.xticks(rotation=45, ha='right')
        plt.ylim(0, max_wert * 1.1) # Einheitliche y-Achse für besseren Vergleich
        plt.tight_layout()
        plt.savefig(f'Konvergierte_Werte_{Dämpfungsfaktor}.png') #Speichern der Diagramme als PNG-Dateien, damit sie später betrachtet werden können.
        plt.show()
        
def BerechnungEigenVektoren(A):
    G = Markovisieren(A,1) #Übergangsmatrix ohne Zufallsanteil, nur die Dangling Nodes werden ersetzt.
    #Die Funktion berechnet die Eigenvektor der Übergangsmatrix A mit dem Eigenwert 1,
    #was dem konvergierten Ranking-Vektor R entspricht.
    eigenwerte, eigenvektoren = np.linalg.eig(G.T) #Gibt alle Eigenwerte und Eigenvektoren der Matrix A zurück. (transponiert, da .eig rechte Eigenvektoren berechnet)
    #np.abs(eigenwerte) berechnet den Betrag jedes Eigenwerts
    #np.argmmin, liefert den Index der Eigenwert mit dem kleinsten Betrag (die Eigenwert 1, da seine Betrag am kleinsten ist, wenn eins abgezogen wird)
    IndexDerEigenvektor = np.argmin(np.abs(eigenwerte - 1)) 
    R = eigenvektoren[:, IndexDerEigenvektor]  
    return R / np.sum(R) #Normierung, damit die Betrag der Vektor 1 ist, damit es stochastisch wird.                  
def main():
    try:
        Modus = int(input("Iterationsmethode (Zufall oder Nutzereingabe) / Eigenvektormethode (Nutzereingabe) (1/2): "))
    except ValueError:
        print("Ungültige Eingabe. Bitte geben Sie 1 oder 2 ein.")
        return main()
    if(Modus == 1):
        try:
            MatrixModus = int(input("Nutzereingabe/Zufällige Generation (1/2): "))
        except ValueError:
            print("Gültige Werte eingeben")
            return main()
        if(MatrixModus == 2):

            #Die Werte für den Markov-Funktion werden von den Nutzern eingegeben, 
            #um die Übergangsmatrix A zu generieren.
            try:
                AnzahlWebseiten = int(input("Geben Sie die Anzahl der Webseiten ein (Max: 100): "))
                AnzahlHubSeiten = int(input("Geben Sie die Anzahl der Hub-Seiten ein (Standard: 1): "))
                HubStaerke = float(input("Geben Sie die Hub-Stärke ein (zwischen 0 und 1): "))
                AnzahlRandSeiten = int(input("Geben Sie die Anzahl der Rand-Seiten ein  : "))
                AnzahlDanglingSeiten = int(input("Geben Sie die Anzahl der Dangling-Seiten ein: "))
            except ValueError:
                print("Ungültige Eingabe. Bitte geben Sie gültige Zahlen ein.")
                time.sleep(1)
                return
            
            if AnzahlWebseiten < 1 or AnzahlWebseiten > 100:
                print("Die Anzahl der Webseiten muss zwischen 1 und 100 liegen.")
                time.sleep(1)
                return
            
            if AnzahlHubSeiten <= 0 or AnzahlHubSeiten >= AnzahlWebseiten - 1:
                print("Die Anzahl der Hub-Seiten darf nicht negativ oder null sein und muss kleiner als die Anzahl der Webseiten - 1 sein.")
                time.sleep(1)
                return
            #Überprüfüng der Eingaben, damit die Anzahl der Hub-Seiten
            #plus die Anzahl der Rand-Seiten plus die Anzahl der Dangling-Seiten nicht größer ist als die
            #Gesamtzahl der Webseiten.
            #Zugangsseite berücksichtigen
            if AnzahlRandSeiten >0:
                effektiveRandSeiten = AnzahlRandSeiten+1
            else:
                effektiveRandSeiten = 0
            if AnzahlHubSeiten + effektiveRandSeiten + AnzahlDanglingSeiten > AnzahlWebseiten:
                print("Zu viele Spezialseiten.")
                time.sleep(1)
                return
            
            Matrizen = Markov(AnzahlWebseiten,AnzahlHubSeiten,HubStaerke,AnzahlRandSeiten,AnzahlDanglingSeiten)
            
            #Die Auswirkungen verschiedener Dämpfungsfaktoren auf die konvergierten 
            #Werte des Ranking-Vektors R werden getestet,
            #indem die TesteVerschiedeneWerte-Funktion mit der generierten 
            #Übergangsmatrix A und dem Anfangsvektor R aufgerufen wird.
            VisualisiereAlle(TesteVerschiedeneWerte(Matrizen))

            time.sleep(1)
        elif(MatrixModus == 1):
            Dimensionen = int(input("Dimensionen der Übergangsmatrix angeben (quadratische Matrix): "))
            Übergangsmatrix = np.zeros((Dimensionen,Dimensionen))
            print("Hinweis: Die Zeilensumme muss 1 sein")

            #Matrix-Eingabe
            for i in range(Dimensionen):
                print(f"{i+1}'te Zeile")
                Zeile = np.zeros((Dimensionen))
                for j in range(Dimensionen):
                    ZeilenWert = float(input(f"Geben sie den {j+1}'te Wert an "))
                    Zeile[j] = ZeilenWert
                print(Zeile)
                Übergangsmatrix[i] = Zeile
            print("Die eingegebene Übergangsmatrix ist:")
            print(Übergangsmatrix)
            print("Konvergierte Werte für die eingegebene Übergangsmatrix mit dem Dämpfungsfaktor 1:")
            print(Konvergiere(np.ones(Dimensionen)/Dimensionen, Markovisieren(Übergangsmatrix, 1)))
    elif(Modus == 2):
        try:
            Dimensionen = int(input("Dimensionen der Übergangsmatrix angeben (quadratische Matrix): "))
            Übergangsmatrix = np.zeros((Dimensionen,Dimensionen))
            print("Hinweis: Die Zeilensumme muss 1 sein")

            #Matrix-Eingabe
            for i in range(Dimensionen):
                print(f"{i+1}'te Zeile")
                Zeile = np.zeros((Dimensionen))
                for j in range(Dimensionen):
                    ZeilenWert = float(input(f"Geben sie den {j+1}'te Wert an "))
                    Zeile[j] = ZeilenWert
                print(Zeile)
                Übergangsmatrix[i] = Zeile
            print("Die eingegebene Übergangsmatrix ist:")
            print(Übergangsmatrix)

            R = BerechnungEigenVektoren(Markovisieren(Übergangsmatrix, 1))
            print("Die stationäre Verteilung (Ranking Vektor R) ist:")
            print(R)
        except ValueError:
            print("Ungültige Eingabe. Bitte geben Sie gültige Zahlen ein.")
            return main()


main()
    
