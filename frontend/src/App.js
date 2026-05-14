import React, { useState } from "react";

function App() {

  const [file, setFile] = useState(null);

  const [question, setQuestion] = useState("");

  const [answer, setAnswer] = useState("");

  // Upload PDF
  const uploadFile = async () => {

    const formData = new FormData();

    formData.append("file", file);

    const response = await fetch("http://127.0.0.1:8000/upload", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    console.log(data);

    alert("PDF Uploaded Successfully");
  };

  // Ask Question
  const askQuestion = async () => {

    const response = await fetch("http://127.0.0.1:8000/chat", {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        question: question
      })
    });

    const data = await response.json();

    setAnswer(data.answer);
  };

  return (
    <div style={{ padding: "50px" }}>

      <h1>RAG PDF Chatbot</h1>

      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
      />

      <br /><br />

      <button onClick={uploadFile}>
        Upload PDF
      </button>

      <hr />

      <input
        type="text"
        placeholder="Ask Question"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        style={{ width: "300px" }}
      />

      <button onClick={askQuestion}>
        Ask
      </button>

      <h3>Answer:</h3>

      <p>{answer}</p>

    </div>
  );
}

export default App;