const API = "http://127.0.0.1:5000"

async function uploadFile(){

    const fileInput = document.getElementById("fileInput")

    if(fileInput.files.length === 0){
        alert("Please select file")
        return
    }

    document.getElementById("uploadLoading").style.display = "block"

    const formData = new FormData()
    formData.append("file", fileInput.files[0])

    try{
        const res = await fetch(API + "/upload",{
            method:"POST",
            body:formData
        })

        const data = await res.json()
        document.getElementById("uploadLoading").style.display = "none"

        if(data.message){
            alert("Upload Success")
        }else{
            alert(data.error || "Upload Failed")
        }

    }catch(error){
        document.getElementById("uploadLoading").style.display = "none"
        alert("Server Error")
        console.log(error)
    }
}

async function askAI(promptText){

    document.getElementById("aiLoading").style.display = "block"
    document.getElementById("response").innerText = ""

    try{
        const res = await fetch(API + "/ask",{
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({
                question:promptText
            })
        })

        const data = await res.json()

        document.getElementById("aiLoading").style.display = "none"
        document.getElementById("response").innerText = data.answer || data.error

    }catch(error){
        document.getElementById("aiLoading").style.display = "none"
        alert("AI Error")
        console.log(error)
    }
}

function askQuestion(){
    const question = document.getElementById("question").value

    if(question === ""){
        alert("Enter question")
        return
    }

    askAI(question)
}

function generateSummary(){
    askAI("Generate a detailed exam-style summary from uploaded file. Use headings, bullet points, and simple language.")
}

function generateMCQ(){
    askAI("Generate 20 MCQ questions from uploaded file. Each MCQ must have 4 options and correct answer.")
}

function generate1Mark(){
    askAI("Generate important 1 mark questions with answers from uploaded file.")
}

function generate2Mark(){
    askAI("Generate important 2 mark questions with answers from uploaded file.")
}

function generate4Mark(){
    askAI("Generate important 4 mark questions with answers from uploaded file.")
}

function generate5Mark(){
    askAI("Generate important 5 mark questions with answers from uploaded file.")
}

function generate7Mark(){
    askAI("Generate important 7 mark exam questions with detailed answers from uploaded file.")
}