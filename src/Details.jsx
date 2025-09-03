import React from "react";
import ReactDOM from "react-dom";
import { useState } from "react";
function Details() {
    const [name, setName] = React.useState("");
    const [location,setLocation] = React.useState("");
    const [manager,setManager] = React.useState("");
    const [phone,setPhone] = React.useState("");
    const [email,setEmail] = React.useState(""); 
    const [error, setError] = useState("");

    return (
        <div className="Details">
            <form>
                <div className="Details-header">
                    <label>
                        Name:
                        <input
                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            placeholder="Enter name"
                        />
                    </label>
                    <label>
                        Location:
                        <input
                            type="text"
                            value={location}
                            onChange={(e) => setLocation(e.target.value)}
                            placeholder="Enter location"
                        />
                    </label>
                    <label>
                        Manager:
                        <input
                            type="text"
                            value={manager}
                            onChange={(e) => setManager(e.target.value)}
                            placeholder="Enter manager's name"
                        />
                    </label>
                    <label>
                        Phone:
                        <input
                            type="text"
                            value={phone}
                            onChange={(e) => setPhone(e.target.value)}
                            placeholder="Enter phone number"
                        />
                    </label>
                    <label>
                        Email:
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="Enter email address"
                        />
                    </label>
                </div>
            </form>
            <p>This page will display details based on the latitude and longitude provided.</p>
        </div>
    );
}