import React, {useEffect, useState} from "react";
import {CalendarDays, MapPin, Ticket, Search, UserRound, LogOut, Plus, X, Clock3, Sparkles} from "lucide-react";
import {request, getToken} from "./api";

const money = n => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:0}).format(n);
function App(){
  const [user,setUser]=useState(()=>JSON.parse(localStorage.getItem("evently_user")||"null"));
  const [events,setEvents]=useState([]), [bookings,setBookings]=useState([]);
  const [query,setQuery]=useState(""), [category,setCategory]=useState("All");
  const [modal,setModal]=useState(""), [notice,setNotice]=useState(""), [busy,setBusy]=useState(false);
  const [form,setForm]=useState({name:"",email:"",password:""});
  const [eventForm,setEventForm]=useState({event_code:"",name:"",venue:"",category:"concert",starts_at:"",ticket_price:499,seats_available:100});
  const [ticketCounts,setTicketCounts]=useState({});
  const [loading,setLoading]=useState(false), [selected,setSelected]=useState(null), [editing,setEditing]=useState(null);
  const [startDate,setStartDate]=useState(""), [endDate,setEndDate]=useState(""), [minPrice,setMinPrice]=useState(""), [maxPrice,setMaxPrice]=useState("");
  async function load(){
    setLoading(true);
    try {
      const publicEvents = await request("/api/events");
      setEvents(publicEvents);
      if(getToken()) setBookings(await request("/api/bookings/me"));
      else setBookings([]);
    } catch(err){ setNotice(err.message); }
    finally { setLoading(false); }
  }
  useEffect(()=>{load();},[user]);
  async function auth(e){
    e.preventDefault(); setBusy(true);
    try{
      const data=await request(`/api/auth/${modal}`,{method:"POST",body:JSON.stringify(form)});
      if(modal==="register"){setNotice("Account created. Please log in.");setModal("login");}
      else {localStorage.setItem("evently_token",data.access_token);localStorage.setItem("evently_user",JSON.stringify(data.user));setUser(data.user);setModal("");setNotice("Welcome back!");}
    }catch(err){setNotice(err.message);}finally{setBusy(false);}
  }
  async function logout(){
    try { if(getToken()) await request("/api/auth/logout", {method:"POST"}); }
    catch {}
    localStorage.removeItem("evently_token");localStorage.removeItem("evently_user");setUser(null);setEvents([]);setBookings([]);
  }
  async function book(event){
    if(!user){ setModal("login"); setNotice("Please log in to book tickets."); return; }
    const quantity=Number(ticketCounts[event.id]||1);
    if(!Number.isInteger(quantity)||quantity<1){setNotice("Ticket quantity must be a whole number of at least 1.");return;}
    if(quantity>event.seats_available){setNotice("Ticket quantity cannot exceed available seats.");return;}
    if(new Date(event.starts_at)<=new Date()){setNotice("This event has already started.");return;}
    try{
      await request(`/api/events/${event.id}/book`,{method:"POST",body:JSON.stringify({tickets:quantity})});
      setSelected(null);setNotice("Tickets booked successfully.");await load();
    }catch(err){setNotice(err.message);}
  }
  async function cancel(id){
    if(!window.confirm("Cancel this booking and restore its tickets?")) return;
    try{await request(`/api/bookings/${id}/cancel`,{method:"POST"});setNotice("Booking cancelled.");load();}
    catch(err){setNotice(err.message);}
  }
  async function addEvent(e){
    e.preventDefault();
    try{await request("/api/events",{method:"POST",body:JSON.stringify({...eventForm,starts_at:new Date(eventForm.starts_at).toISOString(),ticket_price:Number(eventForm.ticket_price),seats_available:Number(eventForm.seats_available)})});setNotice("Event created.");setModal("");load();}
    catch(err){setNotice(err.message);}
  }
  async function search(){
    setLoading(true);
    try{
      const params=new URLSearchParams();
      if(query)params.set("q",query);
      if(category!=="All")params.set("category",category);
      if(startDate)params.set("start_date",new Date(startDate).toISOString());
      if(endDate)params.set("end_date",new Date(`${endDate}T23:59:59`).toISOString());
      if(minPrice!=="")params.set("min_price",minPrice);
      if(maxPrice!=="")params.set("max_price",maxPrice);
      setEvents(await request(`/api/events/search?${params}`));
    }catch(err){setNotice(err.message);}finally{setLoading(false);}
  }
  async function openEvent(event){
    try { setSelected(await request(`/api/events/${event.id}`)); }
    catch(err){ setNotice(err.message); }
  }
  function startEdit(event){
    setEditing(event);
    setEventForm({
      event_code:event.event_code,name:event.name,venue:event.venue,category:event.category,
      starts_at:new Date(event.starts_at).toISOString().slice(0,16),ticket_price:event.ticket_price,seats_available:event.seats_available
    });
    setModal("event");
  }
  function startCreate(){
    setEditing(null);
    setEventForm({event_code:"",name:"",venue:"",category:"concert",starts_at:"",ticket_price:499,seats_available:100});
    setModal("event");
  }
  async function saveEvent(e){
    e.preventDefault(); setBusy(true);
    try{
      const payload={...eventForm,starts_at:new Date(eventForm.starts_at).toISOString(),ticket_price:Number(eventForm.ticket_price),seats_available:Number(eventForm.seats_available)};
      if(editing) await request(`/api/events/${editing.id}`,{method:"PUT",body:JSON.stringify(payload)});
      else await request("/api/events",{method:"POST",body:JSON.stringify(payload)});
      setNotice(editing?"Event updated successfully.":"Event created successfully.");
      setModal(""); setEditing(null); await load();
    }catch(err){ setNotice(err.message); }
    finally { setBusy(false); }
  }
  async function deleteEvent(event){
    if(!window.confirm(`Delete ${event.name}?`)) return;
    try { await request(`/api/events/${event.id}`,{method:"DELETE"}); setSelected(null); setNotice("Event deleted."); await load(); }
    catch(err){ setNotice(err.message); }
  }
  const visible=events;
  return <div className="app-shell">
    <header className="topbar"><a className="brand" href="#"><span className="brand-mark"><Ticket size={20}/></span>evently<span className="dot">.</span></a>
      <nav><a href="#discover">Discover</a><a href="#bookings">My bookings</a></nav>
      <div className="top-actions">{user?<><span className="user-chip"><UserRound size={15}/>{user.name}</span>{user.is_admin&&<button className="btn btn-light" onClick={startCreate}><Plus size={16}/> Add event</button>}<button className="icon-btn" title="Log out" onClick={logout}><LogOut size={18}/></button></>:<><button className="btn btn-light" onClick={()=>setModal("login")}>Log in</button><button className="btn btn-primary" onClick={()=>setModal("register")}>Sign up</button></>}</div>
    </header>
    <main>
      <section className="hero"><div className="hero-copy"><div className="eyebrow"><Sparkles size={14}/> YOUR NEXT GREAT EXPERIENCE</div><h1>Make room for<br/><em>unforgettable</em> moments.</h1><p>Discover the events you'll be talking about. Find your people, book your place, and make it happen.</p><a href="#discover" className="btn btn-white">Explore events <span>↗</span></a></div><div className="hero-art"><div className="orb orb-one"></div><div className="orb orb-two"></div><div className="ticket-art"><span>ADMIT ONE</span><strong>LIVE<br/>MORE.</strong><small>GOOD TIMES • GREAT PEOPLE</small><div className="barcode"></div></div><div className="floating f1">✦ Live music</div><div className="floating f2">◉ New experiences</div></div><div className="hero-bottom"><span>CURATED FOR THE CURIOUS</span><span>SCROLL TO DISCOVER ↓</span></div></section>
      <section id="discover" className="section"><div className="section-head"><div><div className="eyebrow dark">THE GOOD STUFF</div><h2>Find your next <em>thing.</em></h2></div><div className="event-count">{events.length} EVENTS <span>AVAILABLE</span></div></div>
        <div className="filters"><div className="searchbox"><Search size={18}/><input value={query} onChange={e=>setQuery(e.target.value)} onKeyDown={e=>e.key==="Enter"&&search()} placeholder="Search events, artists, venues..."/></div><select value={category} onChange={e=>setCategory(e.target.value)}><option>All</option><option>concert</option><option>conference</option><option>sports</option><option>theatre</option></select></div>
        <div className="advanced-filters"><label>From<input type="date" value={startDate} onChange={e=>setStartDate(e.target.value)}/></label><label>To<input type="date" value={endDate} onChange={e=>setEndDate(e.target.value)}/></label><label>Min ₹<input type="number" min="0" value={minPrice} onChange={e=>setMinPrice(e.target.value)}/></label><label>Max ₹<input type="number" min="0" value={maxPrice} onChange={e=>setMaxPrice(e.target.value)}/></label><button className="btn btn-primary" onClick={search}>Search</button><button className="btn btn-light" onClick={()=>{setQuery("");setCategory("All");setStartDate("");setEndDate("");setMinPrice("");setMaxPrice("");load();}}>Reset all</button></div>
        <div className="event-grid">{visible.map((ev,i)=><article className="event-card" key={ev.id}><button className="event-visual visual-button" onClick={()=>openEvent(ev)} aria-label={`View ${ev.name}`}><span className="event-category">{ev.category}</span><span className="visual-symbol">{["✳","♫","◈","✦"][i%4]}</span><span className="visual-label">VIEW EVENT DETAILS</span></button><div className="event-info"><div className="event-date"><CalendarDays size={14}/>{new Date(ev.starts_at).toLocaleString()}</div><h3>{ev.name}</h3><p><MapPin size={15}/>{ev.venue}</p><div className="card-bottom"><div><strong>{money(ev.ticket_price)}</strong><small>{ev.seats_available} seats left</small></div><div className="book-actions"><input type="number" min="1" max={ev.seats_available} value={ticketCounts[ev.id]||1} onChange={e=>setTicketCounts({...ticketCounts,[ev.id]:e.target.value})}/><button disabled={!ev.seats_available} onClick={()=>book(ev)} className="btn btn-primary">Book</button></div></div>{user?.is_admin&&<div className="admin-card-actions"><button className="btn btn-light" onClick={()=>startEdit(ev)}>Edit</button><button className="btn btn-light danger" onClick={()=>deleteEvent(ev)}>Delete</button></div>}</div></article>)}
        </div>
        {loading&&<div className="no-events">Loading upcoming events...</div>}
        {!loading&&visible.length===0&&<div className="no-events">No events match your search. Try resetting the filters.</div>}
      </section>
      <section id="bookings" className="section bookings-section"><div className="section-head"><div><div className="eyebrow dark">YOUR PLANS</div><h2>Tickets & <em>memories.</em></h2></div></div>
        {!user?<p className="muted">Log in to see your bookings.</p>:bookings.length===0?<p className="muted">You haven't booked anything yet. Your next adventure is waiting.</p>:<div className="booking-list">{bookings.map(b=><div className="booking-row" key={b.id}><div className="booking-icon"><Ticket/></div><div className="booking-main"><b>Booking #{b.id}</b><span>Event #{b.event_id} · {b.tickets} ticket(s) · {money(b.total_price)}</span></div><span className={`status ${b.status}`}>{b.status}</span>{b.status==="confirmed"&&<button className="btn btn-light" onClick={()=>cancel(b.id)}>Cancel</button>}</div>)}</div>}
      </section>
    </main>
    <footer><a className="brand" href="#"><span className="brand-mark"><Ticket size={18}/></span>evently<span className="dot">.</span></a><span>Good things happen when you show up.</span><span>© 2026 EVENTLY</span></footer>
    {notice&&<div className="toast" onClick={()=>setNotice("")}>{notice}<button><X size={14}/></button></div>}
    {modal&&<div className="modal-backdrop" onClick={()=>setModal("")}><div className="modal" onClick={e=>e.stopPropagation()}><button className="modal-close" onClick={()=>setModal("")}><X/></button>{modal==="event"?<><div className="eyebrow dark">ADMIN</div><h2>{editing?"Edit event":"Create an event"}</h2><form onSubmit={saveEvent} className="form-grid">{Object.entries(eventForm).map(([key,value])=><label key={key}>{key.replaceAll("_"," ")}<input required type={key==="starts_at"?"datetime-local":key==="ticket_price"||key==="seats_available"?"number":"text"} value={value} onChange={e=>setEventForm({...eventForm,[key]:e.target.value})}/></label>)}<button className="btn btn-primary" type="submit">{editing?"Save changes":"Create event"}</button></form></>:<><div className="eyebrow dark">WELCOME TO EVENTLY</div><h2>{modal==="login"?"Good to see you.":"Your next story starts here."}</h2><p className="muted">{modal==="login"?"Log in to manage your tickets.":"Create an account to discover and book events."}</p><form onSubmit={auth} className="auth-form">{modal==="register"&&<label>Your name<input required value={form.name} onChange={e=>setForm({...form,name:e.target.value})} placeholder="Alex Morgan"/></label>}<label>Email address<input required type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} placeholder="you@example.com"/></label><label>Password<input required type="password" minLength="8" value={form.password} onChange={e=>setForm({...form,password:e.target.value})} placeholder="At least 8 characters"/></label><button disabled={busy} className="btn btn-primary">{busy?"Please wait...":modal==="login"?"Log in":"Create account"}</button></form><p className="switch-auth">{modal==="login"?"New here?":"Already have an account?"} <button onClick={()=>setModal(modal==="login"?"register":"login")}>{modal==="login"?"Sign up":"Log in"}</button></p></>}</div></div>}
    {selected&&<div className="modal-backdrop" onClick={()=>setSelected(null)}><div className="modal event-detail-modal" onClick={e=>e.stopPropagation()}><button className="modal-close" onClick={()=>setSelected(null)}><X/></button><div className="eyebrow dark">{selected.category}</div><h2>{selected.name}</h2><p className="muted"><CalendarDays size={15}/> {new Date(selected.starts_at).toLocaleString()}</p><p className="muted"><MapPin size={15}/> {selected.venue}</p><div className="detail-price"><strong>{money(selected.ticket_price)}</strong><span>{selected.seats_available} seats available</span></div>{user?<div className="detail-actions"><input type="number" min="1" max={selected.seats_available} value={ticketCounts[selected.id]||1} onChange={e=>setTicketCounts({...ticketCounts,[selected.id]:e.target.value})}/><button disabled={!selected.seats_available} className="btn btn-primary" onClick={async()=>{await book(selected);setSelected(null);}}>Book tickets</button></div>:<button className="btn btn-primary" onClick={()=>{setSelected(null);setModal("login")}}>Log in to book</button>}{user?.is_admin&&<div className="admin-card-actions"><button className="btn btn-light" onClick={()=>{setSelected(null);startEdit(selected)}}>Edit</button><button className="btn btn-light danger" onClick={()=>deleteEvent(selected)}>Delete</button></div>}</div></div>}
  </div>
}
export default App;
