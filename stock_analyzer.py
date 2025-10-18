import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class StockAnalyzer:
    def __init__(self):
        self.stocks = {
            'BRPT.JK': 'Barito Pacific Tbk',
            'TPIA.JK': 'Chandra Asri Petrochemical Tbk', 
            'CUAN.JK': 'Petrindo Jaya Kreasi Tbk',
            'BREN.JK': 'Barito Renewables Energy Tbk',
            'CDIA.JK': 'Chandra Daya Investasi Tbk',
            'PTRO.JK': 'Petrosea Tbk',
            'GZCO.JK': 'Gozco Plantations Tbk',
            'BUVA.JK': 'Bukit Uluwatu Villa Tbk',
            'MINA.JK': 'Sanurhasta Mitra Tbk',
            'RAJA.JK': 'Rukun Raharja Tbk',
            'RATU.JK': 'Raharja Energi Cepu Tbk',
            'SINI.JK': 'Singaraja Putra Tbk'
        }
    
    def get_stock_data_alternative(self, symbol):
        """Coba alternatif data source untuk RSI"""
        try:
            # Coba dari API alternative (contoh: financial modeling prep style)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1y&interval=1d"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if 'chart' in data and 'result' in data['chart']:
                result = data['chart']['result'][0]
                quotes = result['indicators']['quote'][0]
                
                # Extract data
                close_prices = quotes['close']
                high_prices = quotes['high'] 
                low_prices = quotes['low']
                volumes = quotes['volume']
                timestamps = result['timestamp']
                
                # Create DataFrame
                df = pd.DataFrame({
                    'Close': close_prices,
                    'High': high_prices,
                    'Low': low_prices,
                    'Volume': volumes
                }, index=pd.to_datetime(timestamps, unit='s'))
                
                df = df.dropna()
                return df
        except:
            pass
        return None

    def calculate_rsi_manual(self, prices, period=14):
        """Perhitungan RSI manual yang lebih robust"""
        try:
            # Clean data - remove NaN and inf
            prices = prices.replace([np.inf, -np.inf], np.nan).ffill().bfill()
            
            if len(prices) < period + 1:
                return pd.Series([50] * len(prices), index=prices.index)
            
            # Calculate price changes
            delta = prices.diff()
            
            # Separate gains and losses
            gain = delta.where(delta > 0, 0)
            loss = -delta.where(delta < 0, 0)
            
            # Calculate EWMA
            avg_gain = gain.ewm(alpha=1/period, min_periods=period).mean()
            avg_loss = loss.ewm(alpha=1/period, min_periods=period).mean()
            
            # Calculate RS and RSI
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            
            # Handle edge cases
            rsi = rsi.replace([np.inf, -np.inf], 50).ffill().bfill()
            rsi = rsi.clip(0, 100)  # Ensure RSI between 0-100
            
            return rsi
        except Exception as e:
            print(f"    RSI Manual Error: {e}")
            return pd.Series([50] * len(prices), index=prices.index)

    def calculate_technical_indicators(self, data):
        """Menghitung indikator teknikal dengan fallback methods"""
        try:
            # Clean dataframe
            if isinstance(data.columns, pd.MultiIndex):
                new_columns = []
                for col in data.columns:
                    if col[1]:
                        new_columns.append(f"{col[0]}_{col[1]}")
                    else:
                        new_columns.append(col[0])
                data.columns = new_columns
            
            # Find close column
            close_col = None
            for col in data.columns:
                if 'close' in col.lower():
                    close_col = col
                    break
            
            if not close_col:
                return None
            
            df = pd.DataFrame()
            df['Close'] = data[close_col].ffill().bfill()
            
            # Add other columns
            for col_type in ['High', 'Low', 'Volume']:
                matching_cols = [col for col in data.columns if col_type.lower() in col.lower()]
                if matching_cols:
                    df[col_type] = data[matching_cols[0]].ffill().bfill()
            
            if len(df) < 50:
                return None

            # Basic indicators
            df['MA_20'] = df['Close'].rolling(20, min_periods=1).mean()
            df['MA_50'] = df['Close'].rolling(50, min_periods=1).mean()
            
            # EMA for MACD
            df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
            df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()
            df['MACD'] = df['EMA_12'] - df['EMA_26']
            df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
            
            # RSI dengan multiple attempts
            df['RSI'] = self.calculate_rsi_manual(df['Close'])
            
            # Jika RSI masih bermasalah, coba method alternatif
            if df['RSI'].isna().all() or df['RSI'].std() == 0:
                print("    🔄 Using alternative RSI calculation...")
                df['RSI'] = self.calculate_rsi_simple(df['Close'])
            
            # Volume indicators
            if 'Volume' in df.columns:
                df['Volume_MA'] = df['Volume'].rolling(20, min_periods=1).mean()
                df['Volume_Ratio'] = df['Volume'] / df['Volume_MA'].replace(0, 1)
            else:
                df['Volume_Ratio'] = 1
            
            # Support Resistance
            df['Support'] = df['Low'].rolling(20, min_periods=1).min()
            df['Resistance'] = df['High'].rolling(20, min_periods=1).max()
            
            # Final cleanup
            df = df.ffill().bfill()
            
            return df
            
        except Exception as e:
            print(f"    ❌ Technical indicators error: {e}")
            return None

    def calculate_rsi_simple(self, prices, period=14):
        """Alternatif RSI calculation yang lebih simple"""
        try:
            if len(prices) < period + 1:
                return pd.Series([50] * len(prices), index=prices.index)
            
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            return rsi.fillna(50)
        except:
            return pd.Series([50] * len(prices), index=prices.index)

    def get_stock_data_robust(self, symbol):
        """Mendapatkan data saham dengan multiple fallbacks"""
        try:
            # Method 1: yfinance dengan auto_adjust
            print(f"    📥 Downloading {symbol}...")
            stock = yf.download(symbol, period='12mo', progress=False, auto_adjust=True)
            
            if len(stock) > 50:
                print(f"    ✅ Got {len(stock)} days from yfinance")
                return stock
            else:
                print(f"    ⚠️  yfinance data insufficient, trying alternative...")
                # Method 2: Alternative source
                alt_data = self.get_stock_data_alternative(symbol)
                if alt_data is not None and len(alt_data) > 50:
                    print(f"    ✅ Got {len(alt_data)} days from alternative source")
                    return alt_data
            
            return None
            
        except Exception as e:
            print(f"    ❌ Download error: {e}")
            return None

    def analyze_stocks(self):
        """Analisis saham dengan improved error handling"""
        results = []
        
        print("🚀 AI Analisis Saham")
        print("=" * 60)
        
        successful_stocks = 0
        
        for symbol, name in self.stocks.items():
            print(f"\n📊 Analyzing: {symbol} - {name}")
            
            # Get data dengan robust method
            data = self.get_stock_data_robust(symbol)
            if data is None or len(data) < 50:
                print(f"    ⚠️  Insufficient data")
                continue
            
            # Calculate indicators
            data_with_indicators = self.calculate_technical_indicators(data)
            if data_with_indicators is None:
                print(f"    ⚠️  Indicator calculation failed")
                continue
            
            # Ensure we have RSI data
            if 'RSI' not in data_with_indicators.columns or data_with_indicators['RSI'].isna().all():
                print(f"    ⚠️  RSI calculation failed completely")
                continue
            
            # Calculate trend strength
            trend_score, conditions = self.calculate_trend_strength(data_with_indicators)
            
            # Get latest data
            latest = data_with_indicators.iloc[-1]
            
            # Price change
            current_price = latest['Close']
            prev_price = data_with_indicators.iloc[-2]['Close'] if len(data_with_indicators) > 1 else current_price
            price_change_pct = ((current_price - prev_price) / prev_price * 100) if prev_price > 0 else 0
            
            # Volume information
            volume = latest.get('Volume', 0)
            volume_ratio = latest.get('Volume_Ratio', 1)
            
            # Recommendation
            if trend_score >= 7:
                recommendation = "STRONG BUY"
                color_code = "dark_green"
            elif trend_score >= 5:
                recommendation = "BUY" 
                color_code = "light_green"
            elif trend_score >= 3:
                recommendation = "HOLD"
                color_code = "yellow"
            else:
                recommendation = "AVOID"
                color_code = "red"
            
            results.append({
                'Symbol': symbol,
                'Nama Perusahaan': name,
                'Harga (Rp)': round(current_price, 2),
                'Perubahan (%)': round(price_change_pct, 2),
                'Volume': f"{volume:,.0f}",
                'Volume Ratio': round(volume_ratio, 2),
                'MA20': round(latest['MA_20'], 2),
                'RSI': round(latest['RSI'], 1),
                'MACD': round(latest['MACD'], 4),
                'Trend Score': trend_score,
                'Rekomendasi': recommendation,
                'Warna': color_code,
                'Kondisi': ', '.join(conditions[:2]) if conditions else "Data tidak lengkap"
            })
            
            successful_stocks += 1
            print(f"    ✅ Analyzed: RSI {latest['RSI']:.1f}, Score {trend_score}")
        
        print(f"\n✅ Successfully analyzed {successful_stocks} stocks")
        return pd.DataFrame(results)

    def calculate_trend_strength(self, data):
        """Menghitung kekuatan trend dengan improved logic"""
        try:
            latest = data.iloc[-1]
            
            # Check critical values
            required_fields = ['Close', 'MA_20', 'RSI', 'MACD']
            for field in required_fields:
                if field not in latest or pd.isna(latest[field]):
                    return 0, ["Missing critical data"]
            
            price = latest['Close']
            ma_20 = latest['MA_20']
            rsi = latest['RSI']
            macd = latest['MACD']
            macd_signal = latest.get('MACD_Signal', macd)
            
            trend_score = 0
            conditions = []
            
            # Price vs MA
            if price > ma_20:
                trend_score += 2
                conditions.append("Price > MA20")
            
            # RSI conditions
            if 40 <= rsi <= 70:
                trend_score += 2
                conditions.append(f"RSI Good ({rsi:.1f})")
            elif rsi > 70:
                trend_score -= 1
                conditions.append(f"RSI High ({rsi:.1f})")
            elif rsi < 40:
                trend_score += 1
                conditions.append(f"RSI Low ({rsi:.1f})")
            
            # MACD conditions
            if macd > macd_signal:
                trend_score += 2
                conditions.append("MACD Bullish")
            
            # Volume conditions
            vol_ratio = latest.get('Volume_Ratio', 1)
            if vol_ratio > 1.2:
                trend_score += 1
                conditions.append("Volume Strong")
            
            return max(0, trend_score), conditions
            
        except Exception as e:
            print(f"    Trend calculation error: {e}")
            return 0, ["Calculation error"]

def format_excel_with_colors(df, filename='analisis_saham.xlsx'):
    """Membuat laporan Excel dengan formatting warna otomatis"""
    try:
        # Pastikan openpyxl terinstall
        import openpyxl
        from openpyxl.styles import PatternFill, Font, Alignment
        from openpyxl.utils import get_column_letter
        
        # Buat writer
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Urutkan berdasarkan Trend Score
            df_sorted = df.sort_values('Trend Score', ascending=False)
            df_sorted.to_excel(writer, sheet_name='Analisis Saham', index=False)
            
            workbook = writer.book
            worksheet = writer.sheets['Analisis Saham']
            
            # Define color scheme
            color_scheme = {
                'dark_green': PatternFill(start_color='006400', end_color='006400', fill_type='solid'),
                'light_green': PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid'),
                'yellow': PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid'),
                'red': PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')
            }
            
            # Header styling
            header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
            header_font = Font(color='FFFFFF', bold=True)
            header_alignment = Alignment(horizontal='center')
            
            # Style header
            for col in range(1, len(df_sorted.columns) + 1):
                cell = worksheet.cell(row=1, column=col)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
            
            # Apply colors based on recommendation
            for row in range(2, len(df_sorted) + 2):
                # Color for Recommendation column
                rec_cell = worksheet.cell(row=row, column=df_sorted.columns.get_loc('Rekomendasi') + 1)
                color_key = worksheet.cell(row=row, column=df_sorted.columns.get_loc('Warna') + 1).value
                
                if color_key in color_scheme:
                    rec_cell.fill = color_scheme[color_key]
                
                # Color for Trend Score based on value
                trend_score_cell = worksheet.cell(row=row, column=df_sorted.columns.get_loc('Trend Score') + 1)
                trend_score = trend_score_cell.value
                
                if trend_score >= 7:
                    trend_score_cell.fill = color_scheme['dark_green']
                    trend_score_cell.font = Font(color='FFFFFF', bold=True)
                elif trend_score >= 5:
                    trend_score_cell.fill = color_scheme['light_green']
                elif trend_score >= 3:
                    trend_score_cell.fill = color_scheme['yellow']
                else:
                    trend_score_cell.fill = color_scheme['red']
                    trend_score_cell.font = Font(color='FFFFFF', bold=True)
                
                # Color for RSI based on value
                rsi_cell = worksheet.cell(row=row, column=df_sorted.columns.get_loc('RSI') + 1)
                rsi_value = rsi_cell.value
                
                if rsi_value is not None:
                    if rsi_value > 70:
                        rsi_cell.fill = color_scheme['red']
                        rsi_cell.font = Font(color='FFFFFF', bold=True)
                    elif rsi_value < 30:
                        rsi_cell.fill = color_scheme['dark_green']
                        rsi_cell.font = Font(color='FFFFFF', bold=True)
                    elif 50 <= rsi_value <= 70:
                        rsi_cell.fill = color_scheme['light_green']
                
                # Color for Volume Ratio
                vol_ratio_cell = worksheet.cell(row=row, column=df_sorted.columns.get_loc('Volume Ratio') + 1)
                vol_ratio = vol_ratio_cell.value
                
                if vol_ratio is not None:
                    if vol_ratio > 1.5:
                        vol_ratio_cell.fill = color_scheme['dark_green']
                        vol_ratio_cell.font = Font(color='FFFFFF', bold=True)
                    elif vol_ratio > 1.0:
                        vol_ratio_cell.fill = color_scheme['light_green']
                    elif vol_ratio < 0.5:
                        vol_ratio_cell.fill = color_scheme['red']
                        vol_ratio_cell.font = Font(color='FFFFFF', bold=True)
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Hide the 'Warna' column since it's only for internal use
            warna_col = df_sorted.columns.get_loc('Warna') + 1
            worksheet.column_dimensions[get_column_letter(warna_col)].hidden = True
            
            print(f"🎨 Excel report with colors saved as: {filename}")
            
    except ImportError:
        print("⚠️  openpyxl not available, saving as CSV without colors")
        df.to_csv(filename.replace('.xlsx', '.csv'), index=False, encoding='utf-8-sig')
    except Exception as e:
        print(f"❌ Error saving colored Excel: {e}")
        # Fallback to simple CSV
        df.to_csv(filename.replace('.xlsx', '.csv'), index=False, encoding='utf-8-sig')
        print("💾 Backup saved as CSV")

def main():
    """Program utama"""
    print("🚀 AI Analisis Saham Grup Prajogo Pangestu")
    print("📍 Dengan Formatting Excel Berwarna & Volume")
    print("=" * 70)
    
    analyzer = StockAnalyzer()
    results_df = analyzer.analyze_stocks()
    
    if len(results_df) == 0:
        print("❌ Tidak ada saham yang berhasil dianalisis")
        return
    
    # Tampilkan hasil
    print("\n" + "=" * 80)
    print("🏆 HASIL ANALISIS SAHAM GRUP PRAJOGO PANGESTU")
    print("=" * 80)
    
    # Urutkan dan filter
    results_df = results_df.sort_values('Trend Score', ascending=False)
    good_stocks = results_df[results_df['Trend Score'] >= 4]
    
    if len(good_stocks) > 0:
        for _, stock in good_stocks.iterrows():
            print(f"\n📈 {stock['Symbol']} - {stock['Nama Perusahaan']}")
            print(f"   💰 Harga: Rp {stock['Harga (Rp)']:,.2f}")
            print(f"   📊 RSI: {stock['RSI']} | Trend Score: {stock['Trend Score']}/10")
            print(f"   📈 Volume: {stock['Volume']} (Ratio: {stock['Volume Ratio']}x)")
            print(f"   🎯 {stock['Rekomendasi']}")
            print(f"   🔍 {stock['Kondisi']}")
    else:
        print("📊 Tidak ada saham dengan trend kuat saat ini")
        print("\n💡 Semua saham yang dianalisis:")
        for _, stock in results_df.iterrows():
            print(f"   {stock['Symbol']}: RSI {stock['RSI']} | Score {stock['Trend Score']} | {stock['Rekomendasi']}")
    
    # Save to Excel with colors
    format_excel_with_colors(results_df)
    
    # Statistik
    total_analyzed = len(results_df)
    strong_buy = len(results_df[results_df['Rekomendasi'] == 'STRONG BUY'])
    buy = len(results_df[results_df['Rekomendasi'] == 'BUY'])
    
    print(f"\n📈 STATISTIK ANALISIS:")
    print(f"   Total saham dianalisis: {total_analyzed}")
    print(f"   🟢 STRONG BUY: {strong_buy}")
    print(f"   🟡 BUY: {buy}")
    print(f"   ⚪ HOLD: {len(results_df[results_df['Rekomendasi'] == 'HOLD'])}")
    print(f"   🔴 AVOID: {len(results_df[results_df['Rekomendasi'] == 'AVOID'])}")
    
    print(f"\n💡 Volume Ratio Guide:")
    print(f"   > 1.5x: Volume sangat kuat 🟢")
    print(f"   1.0-1.5x: Volume normal 🟡") 
    print(f"   < 0.5x: Volume lemah 🔴")

if __name__ == "__main__":
    main()