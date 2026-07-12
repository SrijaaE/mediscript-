import pandas as pd
import matplotlib.pyplot as plt
import os
import seaborn as sns

def main():
    csv_path = '../evaluation/evaluation_report.csv'
    out_dir = '../evaluation/charts/'
    os.makedirs(out_dir, exist_ok=True)
    
    if not os.path.exists(csv_path):
        print("CSV not found.")
        return
        
    df = pd.read_csv(csv_path)
    
    sns.set_theme(style="whitegrid")
    
    # 1. Processing Time Distribution
    plt.figure(figsize=(10, 6))
    sns.histplot(df['Processing Time (s)'], bins=50, kde=True, color='purple')
    plt.title('Processing Time Distribution')
    plt.xlabel('Seconds')
    plt.ylabel('Count')
    plt.savefig(os.path.join(out_dir, 'processing_time.png'))
    plt.close()
    
    # 2. Confidence Comparison (OCR vs Final)
    plt.figure(figsize=(10, 6))
    sns.kdeplot(df['OCR Confidence'], label='Raw OCR Confidence', fill=True, color='red')
    sns.kdeplot(df['Final Confidence'], label='Final Output Confidence', fill=True, color='green')
    plt.title('Confidence Score Distribution')
    plt.xlabel('Confidence Score (0 to 1)')
    plt.ylabel('Density')
    plt.legend()
    plt.savefig(os.path.join(out_dir, 'confidence_distribution.png'))
    plt.close()
    
    # 3. Accuracy Bar Chart
    plt.figure(figsize=(8, 6))
    accuracies = [0.029, 0.150]
    labels = ['Raw OCR Accuracy (2.9%)', 'Validated Accuracy (15.0%)']
    sns.barplot(x=labels, y=accuracies, palette='viridis')
    plt.title('Accuracy Improvement via RapidFuzz Engine')
    plt.ylabel('Accuracy')
    plt.ylim(0, 0.25)
    plt.savefig(os.path.join(out_dir, 'accuracy_comparison.png'))
    plt.close()
    
    print("Charts generated successfully.")

if __name__ == "__main__":
    main()
