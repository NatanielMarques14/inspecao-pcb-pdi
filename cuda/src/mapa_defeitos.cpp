#include "mapa_defeitos.h"
#include <iostream>

using namespace std;
using namespace cv;

int gerar_mapa_defeitos(const Mat& mascara, const Mat& placa, Mat& mapa, int area_minima) {
    // 1. abertura: apaga manchas menores que a janela 3 x 3
    Mat janela = getStructuringElement(MORPH_ELLIPSE, Size(3, 3));
    Mat limpa;
    morphologyEx(mascara, limpa, MORPH_OPEN, janela);

    // 2. componentes conexos: cada grupo de pixels brancos vizinhos vira uma região
    Mat rotulos, estatisticas, centros;
    int quantidade = connectedComponentsWithStats(limpa, rotulos, estatisticas, centros);

    // 3. desenha na placa (convertida para colorida, para o vermelho aparecer)
    cvtColor(placa, mapa, COLOR_GRAY2BGR);

    int defeitos = 0;
    for (int i = 1; i < quantidade; i++) {   // a região 0 é o fundo preto
        int area = estatisticas.at<int>(i, CC_STAT_AREA);
        if (area < area_minima)
            continue;   // pequena demais: provavelmente ruído

        int x = estatisticas.at<int>(i, CC_STAT_LEFT);
        int y = estatisticas.at<int>(i, CC_STAT_TOP);
        int largura = estatisticas.at<int>(i, CC_STAT_WIDTH);
        int altura = estatisticas.at<int>(i, CC_STAT_HEIGHT);

        // retângulo com uma folga de 10 pixels, para não cobrir o defeito
        rectangle(mapa, Rect(x - 10, y - 10, largura + 20, altura + 20), Scalar(0, 0, 255), 4);

        defeitos++;
        cout << "  Defeito " << defeitos << ": x=" << x << " y=" << y
             << " (" << largura << " x " << altura << ", area " << area << " px)" << endl;
    }
    return defeitos;
}