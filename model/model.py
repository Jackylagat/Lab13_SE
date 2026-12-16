import networkx as nx

from database.DAO import DAO


class Model:
    def __init__(self):
        self._lista_geni = []
        self._dizionario_geni = {}
        self._grafo = None


    # Legge i geni dal database, solo la prima volta
    def _leggi_geni(self):
        if len(self._lista_geni) == 0:
            self._lista_geni = DAO.read_all_genes()
            for g in self._lista_geni:  # Dalla lista costruisco anche il dizionario
                self._dizionario_geni[g.id_gene] = g


    # ESERCIZIO 1, GIÀ IMPLEMENTATO: costruzione del grafo.
    # Legge tutte le righe di interazione dal database ed elimina in Python
    # gli autoanelli e le coppie già inserite nell'altro verso
    def createGraph(self):
        self._leggi_geni()

        if self._grafo is not None:
            return self._grafo

        grafo = nx.Graph()
        grafo.add_nodes_from(self._lista_geni)

        for row in DAO.read_all_raw_interactions():
            gene1 = self._dizionario_geni[row["id_gene1"]]
            gene2 = self._dizionario_geni[row["id_gene2"]]
            if gene1 == gene2:  # Un gene che interagisce con se stesso: non è un arco
                continue
            if not grafo.has_edge(gene1, gene2):  # Se la coppia c'è già (nell'altro verso) non la inserisco di nuovo
                grafo.add_edge(gene1, gene2, correlazione=float(row["correlazione"]))

        self._grafo = grafo
        return self._grafo


    def ricerca_cammino(self, gene_sorgente, soglia):
        """
        ESERCIZIO 2: ricerca ricorsiva del cammino di costo massimo.
        :param gene_sorgente: il gene da cui partire
        :param soglia: soglia minima (esclusa) del peso degli archi
        :return: una tupla (cammino, costo), dove cammino è una lista di Gene.
                 Se non si può percorrere alcun arco, ([gene_sorgente], 0).
        """
        # Creo un grafo filtrato con i pesi maggiori della soglia data
        H = nx.Graph()
        H.add_edges_from((gene1, gene2, corr) for gene1, gene2, corr in self._grafo.edges(data=True) if corr['correlazione'] > soglia)

        self.cammino_massimo = [gene_sorgente]
        self.peso_massimo = -1

        if gene_sorgente not in H:
            return self.cammino_massimo, self.peso_massimo

        self.ricorsione(H, [gene_sorgente], 0)

        return self.cammino_massimo, self.peso_massimo



    def ricorsione(self, H, parziale, peso):
        # Condizione finale:
        if peso > self.peso_massimo:
            self.cammino_massimo = parziale.copy()
            self.peso_massimo = peso

        ultimo_gene = parziale[-1]
        for v in H.neighbors(ultimo_gene):
            if v not in parziale:
                corr = H[ultimo_gene][v]['correlazione']
                parziale.append(v)
                self.ricorsione(H, parziale, peso + corr)
                parziale.pop()



