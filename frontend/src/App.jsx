
import { useState } from "react"

export default function App(){
  const [msg,setMsg]=useState("")
  return (
    <div style={{background:"#111",color:"#0f0",height:"100vh",padding:20}}>
      <h1>Chat App (Fixed Deploy Version)</h1>
      <input value={msg} onChange={e=>setMsg(e.target.value)} />
      <p>{msg}</p>
    </div>
  )
}
