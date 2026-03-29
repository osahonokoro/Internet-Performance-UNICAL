import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Patch
import warnings
warnings.filterwarnings('ignore')

# Set style for professional-looking plots
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Create figures directory if it doesn't exist
import os
if not os.path.exists('analysis_figures'):
    os.makedirs('analysis_figures')

print("="*60)
print("WIRELESS NETWORK PERFORMANCE ANALYSIS - VISUALIZATIONS")
print("="*60)

# ============================================================================
# 1. LOAD ALL GENERATED CSV FILES
# ============================================================================
print("\n1. Loading data files...")

# Load main dataset
master_df = pd.read_csv('master_dataset.csv')
print(f"   ✓ master_dataset.csv: {len(master_df)} packets")

# Load throughput data
throughput_df = pd.read_csv('throughput_vs_load.csv')
print(f"   ✓ throughput_vs_load.csv: {len(throughput_df)} windows")

# Load collision data
collision_df = pd.read_csv('collision_probability.csv')
print(f"   ✓ collision_probability.csv: {len(collision_df)} windows")

# Load retransmission data
retrans_df = pd.read_csv('retransmissions.csv')
print(f"   ✓ retransmissions.csv: {len(retrans_df)} windows")

# Load delay data
delay_df = pd.read_csv('delay_analysis.csv')
print(f"   ✓ delay_analysis.csv: {len(delay_df)} metrics")

# Load optimization results
opt_df = pd.read_csv('optimization_results.csv')
print(f"   ✓ optimization_results.csv: {len(opt_df)} metrics")

# Load summary statistics
summary_df = pd.read_csv('summary_statistics.csv')
print(f"   ✓ summary_statistics.csv: {len(summary_df)} statistics")

# ============================================================================
# 2. THROUGHPUT ANALYSIS
# ============================================================================
print("\n2. Generating throughput visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Throughput Analysis', fontsize=16, fontweight='bold')

# 2a. Throughput over time
ax1 = axes[0, 0]
if len(throughput_df) > 0:
    windows = range(len(throughput_df))
    # Sample for cleaner visualization if too many points
    if len(throughput_df) > 1000:
        sample_idx = np.linspace(0, len(throughput_df)-1, 1000, dtype=int)
        throughput_sample = throughput_df.iloc[sample_idx]
        ax1.plot(sample_idx, throughput_sample['Throughput_bps'] / 1e6, 'b-', linewidth=1.5, alpha=0.7)
    else:
        ax1.plot(windows, throughput_df['Throughput_bps'] / 1e6, 'b-', linewidth=2, marker='o', markersize=2)
    ax1.set_xlabel('Time Window Index', fontsize=11)
    ax1.set_ylabel('Throughput (Mbps)', fontsize=11)
    ax1.set_title('Network Throughput Over Time', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Add average line
    avg_throughput = throughput_df['Throughput_bps'].mean() / 1e6
    ax1.axhline(y=avg_throughput, color='r', linestyle='--', linewidth=2, label=f'Average: {avg_throughput:.2f} Mbps')
    ax1.legend()

# 2b. Throughput distribution histogram
ax2 = axes[0, 1]
if len(throughput_df) > 0:
    throughput_mbps = throughput_df['Throughput_bps'] / 1e6
    ax2.hist(throughput_mbps, bins=50, edgecolor='black', alpha=0.7, color='steelblue')
    ax2.axvline(throughput_mbps.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {throughput_mbps.mean():.2f} Mbps')
    ax2.axvline(throughput_mbps.median(), color='green', linestyle='--', linewidth=2, label=f'Median: {throughput_mbps.median():.2f} Mbps')
    ax2.set_xlabel('Throughput (Mbps)', fontsize=11)
    ax2.set_ylabel('Frequency', fontsize=11)
    ax2.set_title('Throughput Distribution', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

# 2c. Load vs Throughput relationship
ax3 = axes[1, 0]
if len(throughput_df) > 0:
    # Sample if too many points
    if len(throughput_df) > 5000:
        sample_idx = np.random.choice(len(throughput_df), 5000, replace=False)
        plot_df = throughput_df.iloc[sample_idx]
    else:
        plot_df = throughput_df
    
    scatter = ax3.scatter(plot_df['Load_Bytes'], plot_df['Throughput_bps'] / 1e6, 
                         c=plot_df.index, cmap='viridis', alpha=0.5, s=20)
    ax3.set_xlabel('Load (Bytes per window)', fontsize=11)
    ax3.set_ylabel('Throughput (Mbps)', fontsize=11)
    ax3.set_title('Throughput vs Network Load', fontsize=12, fontweight='bold')
    plt.colorbar(scatter, ax=ax3, label='Time Progression')
    ax3.grid(True, alpha=0.3)
    
    # Add trend line
    z = np.polyfit(plot_df['Load_Bytes'], plot_df['Throughput_bps'] / 1e6, 1)
    p = np.poly1d(z)
    ax3.plot(plot_df['Load_Bytes'].sort_values(), p(plot_df['Load_Bytes'].sort_values()), "r--", linewidth=2, 
             label=f'Trend: {z[0]:.4f} Mbps/byte')
    ax3.legend()

# 2d. Cumulative throughput
ax4 = axes[1, 1]
if 'Inflight_Throughput' in master_df.columns:
    time_sorted = master_df.sort_values('Time')
    # Sample for cleaner visualization
    if len(time_sorted) > 5000:
        sample_idx = np.linspace(0, len(time_sorted)-1, 5000, dtype=int)
        time_sorted = time_sorted.iloc[sample_idx]
    ax4.plot(time_sorted['Time'], time_sorted['Inflight_Throughput'] / 1e6, 'g-', linewidth=1.5, alpha=0.7)
    ax4.set_xlabel('Time (seconds)', fontsize=11)
    ax4.set_ylabel('Cumulative Throughput (Mbps)', fontsize=11)
    ax4.set_title('Cumulative In-flight Throughput', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('analysis_figures/Figure_1_Throughput_Analysis.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Figure_1_Throughput_Analysis.png")

# ============================================================================
# 3. COLLISION AND RETRANSMISSION ANALYSIS
# ============================================================================
print("\n3. Generating collision and retransmission visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Collision & Retransmission Analysis', fontsize=16, fontweight='bold')

# 3a. Collision probabilities over time
ax1 = axes[0, 0]
if len(collision_df) > 0:
    # Sample if too many windows
    if len(collision_df) > 2000:
        sample_idx = np.linspace(0, len(collision_df)-1, 2000, dtype=int)
        collision_sample = collision_df.iloc[sample_idx]
        windows = range(len(collision_sample))
        ax1.plot(windows, collision_sample['Potential_Collision_Probability'] * 100, 'r-', linewidth=1.5, 
                 label='Potential Collisions', alpha=0.7)
        ax1.plot(windows, collision_sample['Actual_Collision_Probability'] * 100, 'b-', linewidth=1.5, 
                 label='Actual Collisions', alpha=0.7)
    else:
        windows = range(len(collision_df))
        ax1.plot(windows, collision_df['Potential_Collision_Probability'] * 100, 'r-', linewidth=2, 
                 label='Potential Collisions', marker='s', markersize=2)
        ax1.plot(windows, collision_df['Actual_Collision_Probability'] * 100, 'b-', linewidth=2, 
                 label='Actual Collisions', marker='o', markersize=2)
    
    ax1.set_xlabel('Time Window Index', fontsize=11)
    ax1.set_ylabel('Collision Probability (%)', fontsize=11)
    ax1.set_title('Collision Probability Over Time', fontsize=12, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(bottom=0)

# 3b. Collision probability distribution
ax2 = axes[0, 1]
if len(collision_df) > 0:
    ax2.boxplot([collision_df['Potential_Collision_Probability'] * 100, 
                 collision_df['Actual_Collision_Probability'] * 100], 
                labels=['Potential', 'Actual'], patch_artist=True)
    ax2.set_ylabel('Collision Probability (%)', fontsize=11)
    ax2.set_title('Collision Probability Distribution', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Add mean values
    mean_potential = collision_df['Potential_Collision_Probability'].mean() * 100
    mean_actual = collision_df['Actual_Collision_Probability'].mean() * 100
    ax2.text(1, mean_potential + 1, f'μ={mean_potential:.1f}%', ha='center', fontsize=9)
    ax2.text(2, mean_actual + 1, f'μ={mean_actual:.1f}%', ha='center', fontsize=9)

# 3c. Retransmission rate over time
ax3 = axes[1, 0]
if len(retrans_df) > 0:
    # Sample if too many points
    if len(retrans_df) > 1000:
        sample_idx = np.linspace(0, len(retrans_df)-1, 1000, dtype=int)
        retrans_sample = retrans_df.iloc[sample_idx]
        windows = range(len(retrans_sample))
        ax3.bar(windows, retrans_sample['Retransmission_Rate'] * 100, alpha=0.7, color='coral', 
                width=0.8, label='Retransmission Rate')
        ax3.bar(windows, retrans_sample['Dup_ACK_Rate'] * 100, alpha=0.7, color='lightblue', 
                label='Duplicate ACK Rate', bottom=retrans_sample['Retransmission_Rate'] * 100)
    else:
        windows = range(len(retrans_df))
        ax3.bar(windows, retrans_df['Retransmission_Rate'] * 100, alpha=0.7, color='coral', 
                label='Retransmission Rate')
        ax3.bar(windows, retrans_df['Dup_ACK_Rate'] * 100, alpha=0.7, color='lightblue', 
                label='Duplicate ACK Rate', bottom=retrans_df['Retransmission_Rate'] * 100)
    
    ax3.set_xlabel('Time Window Index', fontsize=11)
    ax3.set_ylabel('Rate (%)', fontsize=11)
    ax3.set_title('Retransmission & Duplicate ACK Rates', fontsize=12, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

# 3d. Correlation: Load vs Collisions
ax4 = axes[1, 1]
if len(collision_df) > 0 and len(throughput_df) > 0:
    # Align data by index
    min_len = min(len(collision_df), len(throughput_df))
    load_bytes = throughput_df['Load_Bytes'].iloc[:min_len]
    actual_collisions = collision_df['Actual_Collision_Probability'].iloc[:min_len] * 100
    
    # Sample for cleaner visualization
    if len(load_bytes) > 5000:
        sample_idx = np.random.choice(len(load_bytes), 5000, replace=False)
        load_bytes = load_bytes.iloc[sample_idx]
        actual_collisions = actual_collisions.iloc[sample_idx]
    
    ax4.scatter(load_bytes, actual_collisions, alpha=0.5, s=15, c='purple')
    ax4.set_xlabel('Network Load (Bytes per window)', fontsize=11)
    ax4.set_ylabel('Actual Collision Probability (%)', fontsize=11)
    ax4.set_title('Collision Probability vs Network Load', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    
    # Add trend line
    z = np.polyfit(load_bytes, actual_collisions, 1)
    p = np.poly1d(z)
    ax4.plot(np.sort(load_bytes), p(np.sort(load_bytes)), "r--", linewidth=2, 
             label=f'Trend: {z[0]:.4f}%/byte')
    ax4.legend()

plt.tight_layout()
plt.savefig('analysis_figures/Figure_2_Collision_Analysis.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Figure_2_Collision_Analysis.png")

# ============================================================================
# 4. DELAY AND LATENCY ANALYSIS
# ============================================================================
print("\n4. Generating delay/latency visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Delay & Latency Analysis', fontsize=16, fontweight='bold')

# 4a. One-way delay over time
ax1 = axes[0, 0]
if 'One_Way_Delay' in master_df.columns:
    # Sample every 500th point for cleaner visualization (508k packets -> ~1000 points)
    sample_rate = max(1, len(master_df) // 1000)
    sampled_df = master_df.iloc[::sample_rate]
    ax1.scatter(sampled_df['Time'], sampled_df['One_Way_Delay'] * 1000, 
                alpha=0.5, s=5, c='blue')
    ax1.set_xlabel('Time (seconds)', fontsize=11)
    ax1.set_ylabel('One-Way Delay (ms)', fontsize=11)
    ax1.set_title('One-Way Delay Over Time', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Add moving average
    if len(master_df) > 100:
        window = min(100, len(master_df) // 10)
        # Sample for moving average
        ma_df = master_df.iloc[::100]  # Take every 100th point for MA
        if len(ma_df) > 10:
            ma = ma_df['One_Way_Delay'].rolling(window=min(50, len(ma_df)//2), min_periods=1).mean() * 1000
            ax1.plot(ma_df['Time'], ma, 'r-', linewidth=2, label='Moving Average')
            ax1.legend()

# 4b. RTT statistics bar chart
ax2 = axes[0, 1]
if len(delay_df) > 0 and 'Value' in delay_df.columns and 'Metric' in delay_df.columns:
    rtt_metrics = delay_df[delay_df['Metric'].str.contains('RTT', na=False)]
    if len(rtt_metrics) > 0:
        metrics_names = rtt_metrics['Metric'].tolist()
        # Convert each value individually to ms
        metrics_values = []
        for val in rtt_metrics['Value'].tolist():
            if isinstance(val, (int, float)):
                metrics_values.append(val * 1000)
            else:
                metrics_values.append(0)
        
        bars = ax2.bar(metrics_names, metrics_values, color='teal', edgecolor='black')
        ax2.set_ylabel('Time (ms)', fontsize=11)
        ax2.set_title('RTT Statistics', fontsize=12, fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, val in zip(bars, metrics_values):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + (max(metrics_values)*0.02), 
                    f'{val:.2f}ms', ha='center', va='bottom', fontsize=9)
        ax2.grid(True, alpha=0.3, axis='y')

# 4c. Delay distribution histogram
ax3 = axes[1, 0]
if 'One_Way_Delay' in master_df.columns:
    delays_ms = master_df[master_df['One_Way_Delay'] > 0]['One_Way_Delay'] * 1000
    if len(delays_ms) > 0:
        # Use fewer bins for better visualization
        bins = min(100, len(delays_ms) // 100)
        ax3.hist(delays_ms, bins=bins, edgecolor='black', alpha=0.7, color='orange')
        ax3.axvline(delays_ms.mean(), color='red', linestyle='--', linewidth=2, 
                   label=f'Mean: {delays_ms.mean():.2f}ms')
        ax3.axvline(delays_ms.median(), color='green', linestyle='--', linewidth=2, 
                   label=f'Median: {delays_ms.median():.2f}ms')
        ax3.set_xlabel('One-Way Delay (ms)', fontsize=11)
        ax3.set_ylabel('Frequency', fontsize=11)
        ax3.set_title('Delay Distribution', fontsize=12, fontweight='bold')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

# 4d. Cumulative delay (CDF)
ax4 = axes[1, 1]
if 'One_Way_Delay' in master_df.columns:
    delays_ms = master_df[master_df['One_Way_Delay'] > 0]['One_Way_Delay'] * 1000
    if len(delays_ms) > 0:
        # Sample for CDF if too many points
        if len(delays_ms) > 10000:
            delays_ms = np.random.choice(delays_ms, 10000, replace=False)
        sorted_delays = np.sort(delays_ms)
        cdf = np.arange(1, len(sorted_delays) + 1) / len(sorted_delays)
        ax4.plot(sorted_delays, cdf, 'b-', linewidth=2)
        ax4.set_xlabel('One-Way Delay (ms)', fontsize=11)
        ax4.set_ylabel('Cumulative Probability', fontsize=11)
        ax4.set_title('Delay CDF (Cumulative Distribution Function)', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        # Mark percentiles
        for p in [50, 90, 95, 99]:
            percentile_val = np.percentile(delays_ms, p)
            ax4.axvline(percentile_val, color='red', linestyle=':', alpha=0.7, linewidth=1.5)
            ax4.text(percentile_val, 0.5, f'{p}%: {percentile_val:.1f}ms', 
                    rotation=90, fontsize=8, ha='right')

plt.tight_layout()
plt.savefig('analysis_figures/Figure_3_Delay_Analysis.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Figure_3_Delay_Analysis.png")

# ============================================================================
# 5. PERFORMANCE DASHBOARD (Summary Metrics)
# ============================================================================
print("\n5. Generating performance dashboard...")

fig, axes = plt.subplots(2, 2, figsize=(14, 12))
fig.suptitle('Network Performance Dashboard', fontsize=16, fontweight='bold')

# 5a. Key performance metrics gauge (horizontal bar chart)
ax1 = axes[0, 0]
if len(opt_df) > 0:
    key_metrics = ['Overall_Throughput_Mbps', 'Efficiency_Percent', 'Retransmission_Rate']
    metric_labels = ['Throughput\n(Mbps)', 'Efficiency\n(%)', 'Retransmission\nRate (%)']
    metric_values = []
    
    for metric in key_metrics:
        val_row = opt_df[opt_df['Metric'] == metric]
        if len(val_row) > 0:
            val = val_row['Value'].values[0]
            if metric == 'Retransmission_Rate':
                val = val * 100  # Convert to percentage
            metric_values.append(val)
        else:
            metric_values.append(0)
    
    bars = ax1.barh(metric_labels, metric_values, color=['#2ecc71', '#3498db', '#e74c3c'])
    ax1.set_xlabel('Value', fontsize=11)
    ax1.set_title('Key Performance Indicators', fontsize=12, fontweight='bold')
    
    # Add value labels
    for bar, val in zip(bars, metric_values):
        ax1.text(val + (max(metric_values) * 0.02), bar.get_y() + bar.get_height()/2, 
                f'{val:.2f}', va='center', fontsize=10, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='x')

# 5b. Protocol distribution pie chart
ax2 = axes[0, 1]
protocol_data = summary_df[summary_df['Statistic'].str.startswith('Protocol_') & 
                          summary_df['Statistic'].str.endswith('_Percent')]
if len(protocol_data) > 0:
    protocols = [s.replace('Protocol_', '').replace('_Percent', '') for s in protocol_data['Statistic']]
    percentages = protocol_data['Value'].values
    # Filter out very small percentages
    mask = percentages > 1
    if sum(mask) > 0:
        protocols = [p for i, p in enumerate(protocols) if mask[i]]
        percentages = percentages[mask]
        others_sum = 100 - sum(percentages)
        if others_sum > 0:
            protocols.append('Others')
            percentages = list(percentages) + [others_sum]
        
        wedges, texts, autotexts = ax2.pie(percentages, labels=protocols, autopct='%1.1f%%',
                                            startangle=90, explode=[0.05] * len(protocols))
        ax2.set_title('Protocol Distribution', fontsize=12, fontweight='bold')

# 5c. TCP Flag analysis
ax3 = axes[1, 0]
tcp_flags = summary_df[summary_df['Statistic'].str.startswith('TCP_Flag_') & 
                       summary_df['Statistic'].str.endswith('_Count')]
if len(tcp_flags) > 0:
    flags = [s.replace('TCP_Flag_', '').replace('_Count', '') for s in tcp_flags['Statistic']]
    counts = tcp_flags['Value'].values
    # Sort by count
    sorted_idx = np.argsort(counts)[::-1]
    flags = [flags[i] for i in sorted_idx]
    counts = [counts[i] for i in sorted_idx]
    
    # Take top 8 flags
    bars = ax3.bar(flags[:8], counts[:8], color='coral', edgecolor='black')
    ax3.set_ylabel('Packet Count', fontsize=11)
    ax3.set_title('TCP Flag Distribution', fontsize=12, fontweight='bold')
    ax3.tick_params(axis='x', rotation=45)
    
    # Add value labels
    for bar, val in zip(bars, counts[:8]):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + (max(counts)*0.01),
                f'{val}', ha='center', va='bottom', fontsize=9)
    ax3.grid(True, alpha=0.3, axis='y')

# 5d. Packet size statistics
ax4 = axes[1, 1]
packet_stats = summary_df[summary_df['Statistic'].str.contains('Packet_Size')]
if len(packet_stats) > 0:
    stats_names = ['Mean', 'Median', 'Min', 'Max']
    stats_values = []
    for stat in stats_names:
        row = packet_stats[packet_stats['Statistic'] == f'Packet_Size_{stat}']
        if len(row) > 0:
            stats_values.append(row['Value'].values[0])
        else:
            stats_values.append(0)
    
    bars = ax4.bar(stats_names, stats_values, color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12'])
    ax4.set_ylabel('Packet Size (bytes)', fontsize=11)
    ax4.set_title('Packet Size Statistics', fontsize=12, fontweight='bold')
    
    # Add value labels
    for bar, val in zip(bars, stats_values):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + (max(stats_values)*0.01),
                f'{val:.0f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('analysis_figures/Figure_4_Performance_Dashboard.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✓ Figure_4_Performance_Dashboard.png")

# ============================================================================
# 6. CORRELATION HEATMAP
# ============================================================================
print("\n6. Generating correlation analysis...")

fig, ax = plt.subplots(figsize=(12, 10))

# Prepare correlation data from multiple dataframes
correlation_data = pd.DataFrame()

# Extract numeric columns from master_df (sample for performance)
if len(master_df) > 50000:
    master_sample = master_df.sample(n=50000, random_state=42)
else:
    master_sample = master_df

numeric_cols = ['Length', 'TCP_Segment_Len', 'Window_Size', 'Throughput', 
                'One_Way_Delay', 'Retransmission', 'Dup_ACK']
available_cols = [col for col in numeric_cols if col in master_sample.columns]

if len(available_cols) > 0:
    for col in available_cols:
        correlation_data[col] = pd.to_numeric(master_sample[col], errors='coerce')
    
    # Drop rows with NaN
    correlation_data = correlation_data.dropna()
    
    if len(correlation_data) > 0:
        # Calculate correlation matrix
        corr_matrix = correlation_data.corr()
        
        # Create heatmap
        im = ax.imshow(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1, aspect='auto')
        
        # Add labels
        ax.set_xticks(range(len(available_cols)))
        ax.set_yticks(range(len(available_cols)))
        ax.set_xticklabels(available_cols, rotation=45, ha='right')
        ax.set_yticklabels(available_cols)
        ax.set_title('Feature Correlation Matrix', fontsize=14, fontweight='bold', pad=20)
        
        # Add colorbar
        plt.colorbar(im, ax=ax, label='Correlation Coefficient')
        
        # Add correlation values in cells
        for i in range(len(available_cols)):
            for j in range(len(available_cols)):
                text = ax.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                              ha="center", va="center", 
                              color="white" if abs(corr_matrix.iloc[i, j]) > 0.5 else "black",
                              fontsize=9)
        
        plt.tight_layout()
        plt.savefig('analysis_figures/Figure_5_Correlation_Heatmap.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("   ✓ Figure_5_Correlation_Heatmap.png")
    else:
        print("   ⚠ Not enough valid data for correlation heatmap")
else:
    print("   ⚠ No numeric columns available for correlation")

# ============================================================================
# 7. SUMMARY REPORT
# ============================================================================
print("\n7. Generating summary report...")

# Create a text report
report_lines = []
report_lines.append("="*70)
report_lines.append("WIRELESS NETWORK PERFORMANCE ANALYSIS REPORT")
report_lines.append("="*70)
report_lines.append("")

# Extract key metrics
if len(opt_df) > 0:
    report_lines.append("KEY PERFORMANCE METRICS:")
    report_lines.append("-" * 40)
    
    key_metrics_display = [
        ('Overall_Throughput_Mbps', 'Overall Throughput', 'Mbps'),
        ('Efficiency_Percent', 'Network Efficiency', '%'),
        ('Retransmission_Rate', 'Retransmission Rate', '%'),
        ('Total_Packets', 'Total Packets Processed', 'packets'),
        ('Total_Time', 'Capture Duration', 'seconds'),
        ('Unique_Flows', 'Unique Flows', 'flows'),
        ('Peak_Throughput_Mbps', 'Peak Throughput', 'Mbps')
    ]
    
    for metric_key, display_name, unit in key_metrics_display:
        row = opt_df[opt_df['Metric'] == metric_key]
        if len(row) > 0:
            val = row['Value'].values[0]
            if metric_key == 'Retransmission_Rate':
                val = val * 100
            report_lines.append(f"  • {display_name}: {val:.2f} {unit}")

# Add delay stats
if len(delay_df) > 0 and 'Value' in delay_df.columns:
    report_lines.append("")
    report_lines.append("LATENCY METRICS:")
    report_lines.append("-" * 40)
    for _, row in delay_df.iterrows():
        if 'RTT' in row['Metric']:
            val = row['Value']
            if isinstance(val, (int, float)):
                if 'StdDev' in row['Metric']:
                    report_lines.append(f"  • {row['Metric']}: {val:.6f} seconds ({val*1000:.3f} ms)")
                else:
                    report_lines.append(f"  • {row['Metric']}: {val:.6f} seconds ({val*1000:.2f} ms)")

# Add collision stats
if len(collision_df) > 0:
    report_lines.append("")
    report_lines.append("COLLISION STATISTICS:")
    report_lines.append("-" * 40)
    avg_potential = collision_df['Potential_Collision_Probability'].mean() * 100
    avg_actual = collision_df['Actual_Collision_Probability'].mean() * 100
    report_lines.append(f"  • Average Potential Collision Probability: {avg_potential:.2f}%")
    report_lines.append(f"  • Average Actual Collision Probability: {avg_actual:.2f}%")
    report_lines.append(f"  • Total Potential Collisions: {collision_df['Potential_Collisions'].sum()}")
    report_lines.append(f"  • Total Actual Collisions: {collision_df['Actual_Collisions'].sum()}")

# Add conclusions
report_lines.append("")
report_lines.append("KEY FINDINGS & CONCLUSIONS:")
report_lines.append("-" * 40)

# Analyze and add insights
if len(opt_df) > 0:
    throughput_row = opt_df[opt_df['Metric'] == 'Overall_Throughput_Mbps']
    efficiency_row = opt_df[opt_df['Metric'] == 'Efficiency_Percent']
    retrans_row = opt_df[opt_df['Metric'] == 'Retransmission_Rate']
    
    if len(throughput_row) > 0:
        throughput = throughput_row['Value'].values[0]
        if throughput < 10:
            report_lines.append("  • Low network throughput detected (<10 Mbps) - suggests potential congestion")
        elif throughput < 50:
            report_lines.append("  • Moderate network throughput - adequate for typical applications")
        else:
            report_lines.append("  • High network throughput - excellent performance")
    
    if len(efficiency_row) > 0:
        efficiency = efficiency_row['Value'].values[0]
        if efficiency < 60:
            report_lines.append("  • Low protocol efficiency - significant overhead from retransmissions/headers")
        elif efficiency < 80:
            report_lines.append("  • Moderate protocol efficiency - room for optimization")
        else:
            report_lines.append("  • High protocol efficiency - minimal overhead")
    
    if len(retrans_row) > 0:
        retrans_rate = retrans_row['Value'].values[0] * 100
        if retrans_rate > 5:
            report_lines.append("  • High retransmission rate - indicates packet loss/collision issues")
        elif retrans_rate > 1:
            report_lines.append("  • Moderate retransmission rate - occasional packet loss")
        else:
            report_lines.append("  • Low retransmission rate - reliable transmission")

if len(collision_df) > 0:
    avg_actual = collision_df['Actual_Collision_Probability'].mean() * 100
    if avg_actual > 10:
        report_lines.append("  • High collision probability - CSMA/CA may need tuning")
    elif avg_actual > 3:
        report_lines.append("  • Moderate collision probability - expected for wireless networks")
    else:
        report_lines.append("  • Low collision probability - good channel conditions")

report_lines.append("")
report_lines.append("="*70)
report_lines.append("Analysis completed successfully!")
report_lines.append(f"All figures saved to: {os.getcwd()}\\analysis_figures")
report_lines.append("="*70)

# Save report
with open('analysis_figures/PERFORMANCE_REPORT.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

# Print report to console
print("\n" + "\n".join(report_lines))

print("\n" + "="*60)
print("✅ VISUALIZATION COMPLETE!")
print(f"📁 All figures saved in: {os.getcwd()}\\analysis_figures")
print("="*60)