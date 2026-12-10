import express from "/home/user/Private/recipe-app/node_modules/express/index.js";
import path from "path";
const d=process.argv[2]; const app=express(); app.use(express.static(d));
app.get(/^(?!\/api).*/,(_q,r)=>r.sendFile(path.join(d,"index.html"))); app.listen(3001,()=>console.log("demo 3001"));
