
function scrollToBottom(){
    setTimeout(() => {
        const chatBox = document.getElementById("chat-box");
        chatBox.scrollTop = chatBox.scrollHeight;
    }, 50);
}

function addMessage(text, className){
    const div = document.createElement("div");
    div.className = className;
    div.innerText = text;

    document.getElementById("chat-box").appendChild(div);

    scrollToBottom();
}

async function sendMessage(){

    const input = document.getElementById("user-input");
    const message = input.value.trim();

    if(!message) return;

    addMessage(message, "user-message");

    input.value = "";

    try{

        const res = await fetch("/chat",{
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({message})
        });

        const data = await res.json();

        let botReply =
`${data.answer}

Category: ${data.category}
Confidence: ${data.confidence}%`;

        addMessage(botReply, "bot-message");

    }
    catch(err){
        addMessage("Server error. Please try again.", "bot-message");
    }
}

// Enter key support
document.getElementById("user-input")
.addEventListener("keypress", function(e){
    if(e.key === "Enter"){
        sendMessage();
    }
});