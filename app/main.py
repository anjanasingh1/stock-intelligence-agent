import streamlit as st
import streamlit.components.v1 as components
import uuid
import json

from utils.agent import stock_agent
from utils.backtest import save_prediction, get_accuracy
from utils.pendo import track as pendo_track

# ---------------- AGENT TRACKING CONFIG ----------------
AGENT_ID = "K3KuU6aHdZMxV7xUXUti1lPMk6U"
MODEL_USED = "models/gemini-2.5-flash"

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Stock Intelligence Agent", layout="wide")

st.title("📊 Stock Intelligence Agent")

# ---------------- IDENTITIES (IMPORTANT) ----------------
# Replace later with real login/user system
VISITOR_ID = "anjana_dev_user"
ACCOUNT_ID = "stock_app"

# ---------------- SESSION STATE ----------------
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = str(uuid.uuid4())
if "last_message_id" not in st.session_state:
    st.session_state.last_message_id = None

# ---------------- PENDO SDK (FRONTEND) ----------------
# NOTE: This runs in Streamlit iframe, so DO NOT rely on window.pendo in console
components.html(f"""
<script>
(function(apiKey){{
    (function(p,e,n,d,o){{
        var v,w,x,y,z;
        o=p[d]=p[d]||{{}};
        o._q=o._q||[];

        v=['initialize','identify','updateOptions','pageLoad','track','trackAgent'];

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


def track_agent_event(event_type, message_id, content, model_used=None, tools_used=None):
    """Inject JavaScript to call pendo.trackAgent() in the frontend."""
    metadata = {
        "agentId": AGENT_ID,
        "conversationId": st.session_state.conversation_id,
        "messageId": message_id,
        "content": content,
    }
    if model_used:
        metadata["modelUsed"] = model_used
    if tools_used:
        metadata["toolsUsed"] = tools_used

    metadata_json = json.dumps(metadata)
    js_code = """
    <script>
    (function() {
        function callTrackAgent() {
            if (typeof pendo !== "undefined" && typeof pendo.trackAgent === "function") {
                pendo.trackAgent("%s", %s);
            } else {
                setTimeout(callTrackAgent, 500);
            }
        }
        callTrackAgent();
    })();
    </script>
    """ % (event_type, metadata_json)
    components.html(js_code, height=0)

# ---------------- USER INPUT ----------------
stock = st.text_input("Enter Stock Symbol", "AAPL")

# ---------------- ACTION 1: ANALYSIS ----------------
if st.button("Run Analysis"):
    prompt_message_id = str(uuid.uuid4())
    user_prompt = f"Analyze stock: {stock}"

    # Track the user prompt via Pendo trackAgent
    track_agent_event(
        event_type="prompt",
        message_id=prompt_message_id,
        content=user_prompt,
    )

    result = stock_agent(stock)

    response_message_id = str(uuid.uuid4())
    st.session_state.last_message_id = response_message_id

    st.success("Analysis Complete")
    st.write(result)

    # Track the agent response via Pendo trackAgent
    track_agent_event(
        event_type="agent_response",
        message_id=response_message_id,
        content=str(result),
        model_used=MODEL_USED,
    )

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

    # ---------------- USER REACTION (FEEDBACK) ----------------
    st.markdown("**Was this analysis helpful?**")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("👍 Helpful", key="thumbs_up"):
            track_agent_event(
                event_type="user_reaction",
                message_id=response_message_id,
                content="positive",
            )
            st.toast("Thanks for your feedback!")
    with col2:
        if st.button("👎 Not Helpful", key="thumbs_down"):
            track_agent_event(
                event_type="user_reaction",
                message_id=response_message_id,
                content="negative",
            )
            st.toast("Thanks for your feedback!")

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
