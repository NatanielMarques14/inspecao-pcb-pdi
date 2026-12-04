#pragma once //impede q o arquivo seja incluido duas vezes no mesmo arquivo de compilação
#include <opencv2/opencv.hpp>

// alinhamento das placas, devolve a testada alinhada e preenche area_valida (255 onde há foto e 0 nas bordas vazias)
cv::Mat alinhar(const cv::Mat& referencia, const cv::Mat& teste, cv::Mat& area_valida);
//a area_valida não tem const pois é um parametro de saída e a função escreve nele