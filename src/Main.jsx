import React from "react";
import ReactDOM from "react-dom";
import { BrowserRouter } from "react-router-dom";
import Latitude from "./Latitude";
function Main() {
    return (
        <BrowserRouter>
            <Latitude />
        </BrowserRouter>
    );
}
export default Main;