from Layers.layer0_1 import compute_layer0_1_pipeline
from Layers.layer2 import compute_layer2_references
from Layers.layer3 import compute_layer3_indicators
from Layers.layer4 import compute_layer4_zscores
from Layers.layer5 import compute_layer5_pillars
from Layers.layer6 import compute_layer6_bhi

if __name__ == "__main__":
    print("=== INÍCIO DO PIPELINE DE CÁLCULO DO BHI & SoH (Layers 2 a 6) ===")
    compute_layer0_1_pipeline()
    compute_layer2_references()
    compute_layer3_indicators()
    compute_layer4_zscores()
    compute_layer5_pillars()
    compute_layer6_bhi()
    print("=== PIPELINE EXECUTADO COM SUCESSO ===")