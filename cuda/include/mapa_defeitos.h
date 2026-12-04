#pragma once
#include <opencv2/opencv.hpp>

// limpa a máscara, agrupa os pixels em regiões e desenha um retângulo em cada uma.
// devolve quantos defeitos foram encontrados.
int gerar_mapa_defeitos(const cv::Mat& mascara, const cv::Mat& placa, cv::Mat& mapa, int area_minima);