import pandas as pd
import numpy as np
import re
import warnings
warnings.filterwarnings('ignore')

def parse_pcap_csv(file_path):
    print(f"Loading data from {file_path}...")
    df = pd.read_csv(file_path)
    
    def extract_tcp_info(info):
        result = {
            'retransmission': False,
            'dup_ack': False,
            'tcp_flag': None,
            'seq': None,
            'ack': None,
            'sack_permitted': False,
            'tcp_segment_len': 0
        }
        
        if pd.isna(info):
            return result
        
        if '[TCP Retransmission]' in str(info):
            result['retransmission'] = True
        if '[TCP Dup ACK' in str(info):  # ✅ Fixed: removed extra parenthesis
            result['dup_ack'] = True
        
        if ' [SYN' in str(info):
            result['tcp_flag'] = 'SYN'
        elif ' [ACK]' in str(info):
            result['tcp_flag'] = 'ACK'
        elif ' [PSH, ACK]' in str(info):
            result['tcp_flag'] = 'PSH+ACK'
        elif ' [FIN, ACK]' in str(info):
            result['tcp_flag'] = 'FIN+ACK'
        elif ' [RST, ACK]' in str(info):
            result['tcp_flag'] = 'RST+ACK'
        elif ' [SYN, ACK]' in str(info):
            result['tcp_flag'] = 'SYN+ACK'
        
        len_match = re.search(r'Len=(\d+)', str(info))
        if len_match:
            result['tcp_segment_len'] = int(len_match.group(1))
        
        seq_match = re.search(r'Seq=(\d+)', str(info))
        if seq_match:
            result['seq'] = int(seq_match.group(1))
        
        ack_match = re.search(r'Ack=(\d+)', str(info))
        if ack_match:
            result['ack'] = int(ack_match.group(1))
        
        if 'SACK' in str(info):
            result['sack_permitted'] = True
        
        return result
    
    tcp_info = df['Info'].apply(extract_tcp_info)
    df['Retransmission'] = tcp_info.apply(lambda x: x['retransmission'])
    df['Dup_ACK'] = tcp_info.apply(lambda x: x['dup_ack'])
    df['TCP_Flag'] = tcp_info.apply(lambda x: x['tcp_flag'])
    df['Seq_Num'] = tcp_info.apply(lambda x: x['seq'])
    df['Ack_Num'] = tcp_info.apply(lambda x: x['ack'])
    df['TCP_Segment_Len'] = tcp_info.apply(lambda x: x['tcp_segment_len'])
    df['SACK_Permitted'] = tcp_info.apply(lambda x: x['sack_permitted'])
    
    df['Throughput'] = (df['Length'] * 8) / (df['Time'].diff() + 1e-10)
    df['Throughput'] = df['Throughput'].fillna(0)
    df['Cumulative_Bytes'] = df['Length'].cumsum()
    df['Inflight_Throughput'] = (df['Cumulative_Bytes'] * 8) / (df['Time'] + 1e-10)
    
    df['Flow'] = df['Source'] + '_' + df['Destination']
    df['Prev_Time'] = df.groupby('Flow')['Time'].shift(1)
    df['Prev_Source'] = df.groupby('Flow')['Source'].shift(1)
    df['One_Way_Delay'] = np.where(df['Prev_Source'] != df['Source'], df['Time'] - df['Prev_Time'], 0)
    df['One_Way_Delay'] = df['One_Way_Delay'].fillna(0)
    df['Bytes_In_Flight'] = df.groupby('Flow')['TCP_Segment_Len'].cumsum()
    df['Bytes_Since_Last_PSH'] = df.groupby('Flow')['TCP_Segment_Len'].cumsum()
    
    if 'Window' in df.columns:
        df.rename(columns={'Window': 'Window_Size'}, inplace=True)
    else:
        df['Window_Size'] = 0
    
    master_columns = ['No.', 'Time', 'Source', 'Destination', 'Protocol', 'Length', 'Info',
                      'TCP_Flag', 'TCP_Segment_Len', 'Bytes_In_Flight', 'Bytes_Since_Last_PSH',
                      'Window_Size', 'Ack_Num', 'Seq_Num', 'SACK_Permitted',
                      'Throughput', 'Inflight_Throughput', 'One_Way_Delay',
                      'Retransmission', 'Dup_ACK']
    master_dataset = df[master_columns].copy()
    master_dataset.to_csv('master_dataset.csv', index=False)
    print("✓ master_dataset.csv created")
    
    window_size = 1.0
    max_time = df['Time'].max()
    time_windows = np.arange(0, max_time + window_size, window_size)
    throughput_data = []
    for i in range(len(time_windows) - 1):
        window_start = time_windows[i]
        window_end = time_windows[i + 1]
        window_df = df[(df['Time'] >= window_start) & (df['Time'] < window_end)]
        if len(window_df) > 0:
            total_bytes = window_df['Length'].sum()
            total_bits = total_bytes * 8
            throughput = total_bits / window_size
            throughput_data.append({
                'Time_Window': f"{window_start:.1f}-{window_end:.1f}",
                'Throughput_bps': throughput,
                'Load_Bytes': total_bytes
            })
    throughput_df = pd.DataFrame(throughput_data)
    throughput_df.to_csv('throughput_vs_load.csv', index=False)
    print("✓ throughput_vs_load.csv created")
    
    time_window = 0.1
    time_bins = np.arange(0, max_time + time_window, time_window)
    collision_data = []
    for i in range(len(time_bins) - 1):
        window_start = time_bins[i]
        window_end = time_bins[i + 1]
        window_df = df[(df['Time'] >= window_start) & (df['Time'] < window_end)]
        if len(window_df) > 0:
            time_groups = window_df.groupby('Time').size()
            potential_collisions = (time_groups > 1).sum()
            total_packets = len(window_df)
            collision_prob = potential_collisions / total_packets if total_packets > 0 else 0
            actual_collisions = window_df['Retransmission'].sum() + window_df['Dup_ACK'].sum()
            actual_collision_prob = actual_collisions / total_packets if total_packets > 0 else 0
            collision_data.append({
                'Time_Window': f"{window_start:.1f}-{window_end:.1f}",
                'Potential_Collision_Probability': collision_prob,
                'Actual_Collision_Probability': actual_collision_prob,
                'Potential_Collisions': potential_collisions,
                'Actual_Collisions': actual_collisions,
                'Total_Packets': total_packets
            })
    collision_df = pd.DataFrame(collision_data)
    collision_df.to_csv('collision_probability.csv', index=False)
    print("✓ collision_probability.csv created")
    
    time_window = 1.0
    time_bins = np.arange(0, max_time + time_window, time_window)
    retrans_data = []
    for i in range(len(time_bins) - 1):
        window_start = time_bins[i]
        window_end = time_bins[i + 1]
        window_df = df[(df['Time'] >= window_start) & (df['Time'] < window_end)]
        if len(window_df) > 0:
            retrans_count = window_df['Retransmission'].sum()
            dup_ack_count = window_df['Dup_ACK'].sum()
            total_packets = len(window_df)
            retrans_data.append({
                'Time_Window': f"{window_start:.1f}-{window_end:.1f}",
                'Retransmission_Count': retrans_count,
                'Dup_ACK_Count': dup_ack_count,
                'Total_Packets': total_packets,
                'Retransmission_Rate': retrans_count / total_packets if total_packets > 0 else 0,
                'Dup_ACK_Rate': dup_ack_count / total_packets if total_packets > 0 else 0
            })
    retrans_df = pd.DataFrame(retrans_data)
    retrans_df.to_csv('retransmissions.csv', index=False)
    print("✓ retransmissions.csv created")
    
    delay_data = []
    for flow in df['Flow'].unique():
        flow_df = df[df['Flow'] == flow].sort_values('Time')
        for idx, row in flow_df.iterrows():
            if row['TCP_Flag'] in ['SYN', 'PSH+ACK'] and row['TCP_Segment_Len'] > 0:
                later_packets = flow_df[flow_df['Time'] > row['Time']]
                ack_packet = later_packets[(later_packets['TCP_Flag'] == 'ACK') & (later_packets['Ack_Num'] > row['Seq_Num'])].head(1)
                if len(ack_packet) > 0:
                    rtt = ack_packet.iloc[0]['Time'] - row['Time']
                    delay_data.append({
                        'Flow': flow,
                        'Request_Time': row['Time'],
                        'Response_Time': ack_packet.iloc[0]['Time'],
                        'RTT': rtt,
                        'Request_Seq': row['Seq_Num'],
                        'Response_Ack': ack_packet.iloc[0]['Ack_Num'],
                        'Packet_Type': 'Request-Response'
                    })
    
    if len(delay_data) > 0:
        delay_df = pd.DataFrame(delay_data)
        delay_stats = []
        delay_stats.append({'Metric': 'Average_RTT', 'Value': delay_df['RTT'].mean(), 'Unit': 'seconds'})
        delay_stats.append({'Metric': 'Min_RTT', 'Value': delay_df['RTT'].min(), 'Unit': 'seconds'})
        delay_stats.append({'Metric': 'Max_RTT', 'Value': delay_df['RTT'].max(), 'Unit': 'seconds'})
        delay_stats.append({'Metric': 'RTT_StdDev', 'Value': delay_df['RTT'].std(), 'Unit': 'seconds'})
        delay_stats.append({'Metric': 'Total_Request_Response_Pairs', 'Value': len(delay_df), 'Unit': 'count'})
        delay_stats_df = pd.DataFrame(delay_stats)
        delay_stats_df.to_csv('delay_analysis.csv', index=False)
    else:
        pd.DataFrame({'Note': ['No delay measurements available']}).to_csv('delay_analysis.csv', index=False)
    print("✓ delay_analysis.csv created")
    
    total_packets = len(df)
    total_bytes = df['Length'].sum()
    total_bits = total_bytes * 8
    total_time = df['Time'].max() - df['Time'].min()
    retransmissions = df['Retransmission'].sum()
    dup_acks = df['Dup_ACK'].sum()
    overall_throughput = total_bits / total_time if total_time > 0 else 0
    data_packets = df[df['TCP_Segment_Len'] > 0]
    data_bytes = data_packets['TCP_Segment_Len'].sum()
    overhead_bytes = total_bytes - data_bytes
    efficiency = data_bytes / total_bytes if total_bytes > 0 else 0
    unique_flows = df['Flow'].nunique()
    
    optimization_results = [
        {'Metric': 'Total_Packets', 'Value': total_packets, 'Unit': 'packets'},
        {'Metric': 'Total_Bytes', 'Value': total_bytes, 'Unit': 'bytes'},
        {'Metric': 'Total_Time', 'Value': total_time, 'Unit': 'seconds'},
        {'Metric': 'Overall_Throughput', 'Value': overall_throughput, 'Unit': 'bps'},
        {'Metric': 'Overall_Throughput_Mbps', 'Value': overall_throughput / 1e6, 'Unit': 'Mbps'},
        {'Metric': 'Retransmission_Count', 'Value': retransmissions, 'Unit': 'packets'},
        {'Metric': 'Duplicate_ACK_Count', 'Value': dup_acks, 'Unit': 'packets'},
        {'Metric': 'Retransmission_Rate', 'Value': retransmissions / total_packets if total_packets > 0 else 0, 'Unit': 'ratio'},
        {'Metric': 'Data_Bytes', 'Value': data_bytes, 'Unit': 'bytes'},
        {'Metric': 'Overhead_Bytes', 'Value': overhead_bytes, 'Unit': 'bytes'},
        {'Metric': 'Efficiency', 'Value': efficiency, 'Unit': 'ratio'},
        {'Metric': 'Efficiency_Percent', 'Value': efficiency * 100, 'Unit': '%'},
        {'Metric': 'Unique_Flows', 'Value': unique_flows, 'Unit': 'flows'},
        {'Metric': 'Peak_Throughput', 'Value': df['Throughput'].max(), 'Unit': 'bps'},
        {'Metric': 'Peak_Throughput_Mbps', 'Value': df['Throughput'].max() / 1e6, 'Unit': 'Mbps'},
    ]
    optimization_df = pd.DataFrame(optimization_results)
    optimization_df.to_csv('optimization_results.csv', index=False)
    print("✓ optimization_results.csv created")
    
    protocol_counts = df['Protocol'].value_counts()
    tcp_flag_counts = df[df['Protocol'] == 'TCP']['TCP_Flag'].value_counts()
    inter_arrival = df['Time'].diff().dropna()
    
    summary_stats = [
        {'Statistic': 'Packet_Size_Mean', 'Value': df['Length'].mean(), 'Unit': 'bytes'},
        {'Statistic': 'Packet_Size_Median', 'Value': df['Length'].median(), 'Unit': 'bytes'},
        {'Statistic': 'Packet_Size_Std', 'Value': df['Length'].std(), 'Unit': 'bytes'},
        {'Statistic': 'Packet_Size_Min', 'Value': df['Length'].min(), 'Unit': 'bytes'},
        {'Statistic': 'Packet_Size_Max', 'Value': df['Length'].max(), 'Unit': 'bytes'},
        {'Statistic': 'Capture_Duration', 'Value': total_time, 'Unit': 'seconds'},
        {'Statistic': 'Packets_Per_Second', 'Value': total_packets / total_time if total_time > 0 else 0, 'Unit': 'pps'},
        {'Statistic': 'Bytes_Per_Second', 'Value': total_bytes / total_time if total_time > 0 else 0, 'Unit': 'Bps'},
    ]
    
    if len(inter_arrival) > 0:
        summary_stats.append({'Statistic': 'Interarrival_Mean', 'Value': inter_arrival.mean(), 'Unit': 'seconds'})
        summary_stats.append({'Statistic': 'Interarrival_Median', 'Value': inter_arrival.median(), 'Unit': 'seconds'})
        summary_stats.append({'Statistic': 'Interarrival_Std', 'Value': inter_arrival.std(), 'Unit': 'seconds'})
    
    for proto, count in protocol_counts.head(10).items():
        summary_stats.append({'Statistic': f'Protocol_{proto}_Count', 'Value': count, 'Unit': 'packets'})
        summary_stats.append({'Statistic': f'Protocol_{proto}_Percent', 'Value': count / total_packets * 100, 'Unit': '%'})
    
    for flag, count in tcp_flag_counts.items():
        if flag:
            summary_stats.append({'Statistic': f'TCP_Flag_{flag}_Count', 'Value': count, 'Unit': 'packets'})
    
    summary_df = pd.DataFrame(summary_stats)
    summary_df.to_csv('summary_statistics.csv', index=False)
    print("✓ summary_statistics.csv created")
    
    print("\n" + "="*50)
    print("Analysis complete! Generated files:")
    print("  - master_dataset.csv")
    print("  - throughput_vs_load.csv")
    print("  - collision_probability.csv")
    print("  - retransmissions.csv")
    print("  - delay_analysis.csv")
    print("  - optimization_results.csv")
    print("  - summary_statistics.csv")
    print("="*50)
    print(f"\nFiles saved to: {__import__('os').getcwd()}")

if __name__ == "__main__":
    parse_pcap_csv(r"C:\Users\user\Desktop\Backup_Otala\Osahon\Project 2026\Uguru Felix\FZX-Wireless-Network-Packet2.csv")