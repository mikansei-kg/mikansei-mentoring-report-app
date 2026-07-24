import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="みかんちゃんメンタリングレポート生成", page_icon="🍊", layout="wide")

st.title("🍊 週間学習メンタリングレポート生成アプリ")
st.caption("会話ログを貼り付けるだけで、テキストレポートを自動作成します。")

# サイドバー：APIキーの入力
with st.sidebar:
    st.header("⚙️ 設定")
    api_key = st.text_input("Gemini API Keyを入力", type="password")
    st.markdown("[Gemini API Keyの取得はこちら](https://aistudio.google.com/app/apikey)")

# メインエリア：会話ログの入力
log_input = st.text_area("会話ログを貼り付けてください", height=300, placeholder="ここにAIや生徒との会話テキストをペースト...")

if st.button("🚀 レポートを生成する", type="primary"):
    if not api_key:
        st.error("左側のサイドバーにGemini API Keyを入力してください。")
    elif not log_input:
        st.warning("会話ログを入力してください。")
    else:
        with st.spinner("AIがレポートを作成中...🍊"):
            try:
                genai.configure(api_key=api_key)
                
                # 利用可能なモデルを自動取得して最新を選択する安全なコード
                available_models = [
                    m.name for m in genai.list_models() 
                    if 'generateContent' in m.supported_generation_methods
                ]
                
                # flashモデルを優先選択、無ければ利用可能な最初のモデルを使用
                chosen_model = None
                for m in available_models:
                    if 'flash' in m:
                        chosen_model = m
                        break
                if not chosen_model and available_models:
                    chosen_model = available_models[0]
                
                model = genai.GenerativeModel(chosen_model)
                
                prompt = f"""
                以下の会話ログから「テキスト用レポート」を作成してください。

                【会話ログ】
                {log_input}

                【フォーマット】
                【週間学習メンタリングレポート】
                対象期間: [推測される日付]
                生徒名: [生徒名（不明なら〇〇さん）]
                担当コーチ: [コーチ名]

                ■ 1. 今週のハイライト（メンターからの総評）
                ■ 2. 現在の学習状況と振り返り
                ■ 3. 翌週の学習スケジュール & ToDo
                --------------------------------------------------
                【保護者様へ：ご家庭での見守りとサポートのお願い】
                ◆ メンターから見た今週のご様子
                ◆ 「後で効いてくる」今週のおすすめの声掛け
                ◆ 今週、少し控えたいお声掛け
                """
                
                response = model.generate_content(prompt)
                st.success("レポートが完成しました！")
                st.subheader("📝 テキストレポート（コピー用）")
                st.code(response.text, language="text")

            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
