export interface Prediction {
    label: string;
    score: number;
}

export interface ReportPrediction {
    predictions: Prediction[];
}
