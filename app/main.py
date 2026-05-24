import streamlit as st
import streamlit.components.v1 as components

from utils.agent import stock_agent
from utils.backtest import save_prediction, get_accuracy
from utils.pendo import track as pendo_track

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Stock Intelligence Agent", layout="wide")

st.title("📊 Stock Intelligence Agent")

# ---------------- IDENTITIES (IMPORTANT) ----------------
# Replace later with real login/user system
VISITOR_ID = "anjana_dev_user"
ACCOUNT_ID = "stock_app"

# ---------------- PENDO SDK (FRONTEND) ----------------
# NOTE: This runs in Streamlit iframe, so DO NOT rely on window.pendo in console
components.html(f"""
<script>
(function(apiKey){{
    (function(p,e,n,d,o){{
        var v,w,x,y,z;
        o=p[d]=p[d]||{{}};
        o._q=o._q||[];

        v=['initialize','identify','updateOptions','pageLoad','track'];

        for(w=0,x=v.length;w<x;++w)(function(m){{
            o[m]=o[m]||function(){{
                o._q[m===v[0]?'unshift':'push']([m].concat([].slice.call(arguments,0)));
            }};
        }})(v[w]);

        y=e.createElement(n);
        y.async=true;
        y.src='https://cdn.pendo.io/agent/static/'+apiKey+'/pendo.js';

        z=e.getElementsByTagName(n)[0];
        z.parentNode.insertBefore(y,z);
    }})(window,document,'script','pendo');
}})('478ba254-a986-4099-ae9e-331bc2654ce9');

window.addEventListener("load", function () {{
    if (typeof pendo !== "undefined") {{
        pendo.initialize({{
            visitor: {{
                id: "{VISITOR_ID}"
            }},
            account: {{
                id: "{ACCOUNT_ID}"
            }}
        }});
    }} else {{
        console.log("Pendo not loaded in this context (Streamlit iframe expected)");
    }}
}});
</script>
""", height=0)

# ---------------- USER INPUT ----------------
stock = st.text_input("Enter Stock Symbol", "AAPL")

# ---------------- ACTION 1: ANALYSIS ----------------
if st.button("Run Analysis"):
    result = stock_agent(stock)

    st.success("Analysis Complete")
    st.write(result)

    # Backend tracking (server-side event)
    pendo_track(
        "stock_analysis_performed",
        {
            "stock": stock,
            "result_size": len(str(result))
        },
        visitor_id=VISITOR_ID,
        account_id=ACCOUNT_ID
    )

# ---------------- ACTION 2: BACKTEST ----------------
if st.button("Check Accuracy"):
    acc = get_accuracy()

    st.metric("Model Accuracy", f"{acc}%")

    # Backend tracking
    pendo_track(
        "backtest_accuracy_retrieved",
        {
            "accuracy": acc
        },
        visitor_id=VISITOR_ID,
        account_id=ACCOUNT_ID
    )

# ---------------- DEBUG HELP ----------------
st.caption("If Pendo is not showing data, check browser Network tab for cdn.pendo.io calls.")
