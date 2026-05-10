import os

part2_jsx = """
function StudentDashboard({ user, token, onLogout }) {
    const [data, setData] = useState(null);
    useEffect(() => {
        fetch('/student/dashboard', { headers: { Authorization: `Bearer ${token}` } })
            .then(r => r.json())
            .then(d => setData(d));
    }, [token]);

    if (!data) return <div className="min-h-screen bg-slate-50 flex items-center justify-center font-outfit text-xl">Loading...</div>;

    return (
        <div className="min-h-screen bg-slate-50 font-outfit">
            <Navbar user={user} role="student" onLogout={onLogout} />
            <div className="max-w-6xl mx-auto p-6 space-y-6">
                <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 flex items-center gap-6">
                    <div className="w-24 h-24 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center text-4xl font-bold">
                        {data.full_name.charAt(0)}
                    </div>
                    <div>
                        <h2 className="text-3xl font-bold text-slate-800">{data.full_name}</h2>
                        <div className="flex gap-4 mt-2 text-slate-500">
                            <span>ID: {data.username}</span>
                            <span>Branch: {data.branch || 'N/A'}</span>
                            <span>Semester: {data.semester || 'N/A'}</span>
                        </div>
                    </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                        <h3 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2"><span>📊</span> Academic Performance</h3>
                        <div className="overflow-x-auto">
                            <table className="w-full text-left">
                                <thead>
                                    <tr className="text-slate-400 border-b border-slate-100">
                                        <th className="pb-3 font-medium">Subject</th>
                                        <th className="pb-3 font-medium">Internal</th>
                                        <th className="pb-3 font-medium">Sessional</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {data.marks.map(m => (
                                        <tr key={m.id} className="border-b border-slate-50 hover:bg-slate-50">
                                            <td className="py-3 text-slate-700 font-medium">{m.subject}</td>
                                            <td className="py-3 text-slate-600">{m.internal}</td>
                                            <td className="py-3 text-slate-600">{m.sessional}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>

                    <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                        <h3 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2"><span>📅</span> Attendance</h3>
                        <div className="space-y-4">
                            {data.attendance.map(a => {
                                const pct = a.total_classes > 0 ? Math.round((a.attended_classes/a.total_classes)*100) : 0;
                                return (
                                    <div key={a.id}>
                                        <div className="flex justify-between text-sm mb-1">
                                            <span className="font-medium text-slate-700">{a.subject}</span>
                                            <span className={pct < 75 ? 'text-red-500 font-medium' : 'text-green-500 font-medium'}>{pct}% ({a.attended_classes}/{a.total_classes})</span>
                                        </div>
                                        <div className="w-full bg-slate-100 rounded-full h-2.5">
                                            <div className={`h-2.5 rounded-full ${pct < 75 ? 'bg-red-500' : 'bg-green-500'}`} style={{width: `${pct}%`}}></div>
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                </div>

                <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                    <h3 className="text-xl font-bold text-slate-800 mb-4 flex items-center gap-2"><span>💳</span> Fee Status</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        {data.fees.map(f => (
                            <div key={f.id} className={`p-4 rounded-xl border ${f.is_paid ? 'bg-green-50 border-green-200' : 'bg-orange-50 border-orange-200'}`}>
                                <div className="text-sm text-slate-500 mb-1">Semester {f.semester}</div>
                                <div className="text-2xl font-bold text-slate-800 mb-2">₹{f.total_amount - f.paid_amount} <span className="text-sm font-normal text-slate-500">pending</span></div>
                                <div className="flex justify-between items-center text-sm">
                                    <span className="text-slate-600">Total: ₹{f.total_amount}</span>
                                    <span className={`px-2 py-1 rounded-md font-medium ${f.is_paid ? 'bg-green-100 text-green-700' : 'bg-orange-100 text-orange-700'}`}>
                                        {f.is_paid ? 'Paid' : 'Pending'}
                                    </span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}

function TeacherDashboard({ user, token, onLogout }) {
    const [students, setStudents] = useState([]);
    const [subject, setSubject] = useState(null);
    const [toast, setToast] = useState(null);
    const [markUpdate, setMarkUpdate] = useState({});
    const [attUpdate, setAttUpdate] = useState({});

    const fetchData = async () => {
        const sr = await fetch('/teacher/my-subject', { headers: { Authorization: `Bearer ${token}` } });
        const sd = await sr.json();
        setSubject(sd.subject);

        const r = await fetch('/teacher/students', { headers: { Authorization: `Bearer ${token}` } });
        const d = await r.json();
        setStudents(d);
        
        const initialMarks = {};
        const initialAtt = {};
        d.forEach(st => {
            st.marks.forEach(m => initialMarks[`${st.id}_${m.id}`] = { internal: m.internal, sessional: m.sessional });
            st.attendance.forEach(a => initialAtt[`${st.id}_${a.id}`] = { total: a.total_classes, attended: a.attended_classes });
        });
        setMarkUpdate(initialMarks);
        setAttUpdate(initialAtt);
    };

    useEffect(() => { fetchData(); }, [token]);

    const showToast = (msg, type='success') => setToast({msg, type});

    const saveMark = async (studentId, markId) => {
        const payload = markUpdate[`${studentId}_${markId}`];
        const r = await fetch(`/teacher/student/${studentId}/marks/${markId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body: JSON.stringify(payload)
        });
        if(r.ok) {
            showToast('Marks saved successfully!');
            fetchData();
        } else {
            const err = await r.json();
            showToast(err.detail || 'Failed to save marks', 'error');
        }
    };

    const saveAtt = async (studentId, attId) => {
        const payload = attUpdate[`${studentId}_${attId}`];
        const r = await fetch(`/teacher/student/${studentId}/attendance/${attId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body: JSON.stringify({ total_classes: payload.total, attended_classes: payload.attended })
        });
        if(r.ok) {
            showToast('Attendance saved successfully!');
            fetchData();
        } else {
            const err = await r.json();
            showToast(err.detail || 'Failed to save attendance', 'error');
        }
    };

    if(!subject) return <div className="min-h-screen bg-slate-50 flex items-center justify-center font-outfit text-xl">Loading...</div>;

    return (
        <div className="min-h-screen bg-slate-50 font-outfit">
            <Navbar user={user} role="teacher" onLogout={onLogout} />
            {toast && <Toast msg={toast.msg} type={toast.type} onClose={() => setToast(null)} />}
            
            <div className="max-w-6xl mx-auto p-6 space-y-6">
                <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-bold text-slate-800">Faculty Dashboard</h2>
                        <p className="text-slate-500">Manage marks and attendance for your assigned subject.</p>
                    </div>
                    <div className="bg-blue-50 border border-blue-100 px-4 py-2 rounded-xl">
                        <span className="text-blue-500 text-sm font-medium block">Assigned Subject</span>
                        <span className="text-blue-700 font-bold text-lg">{subject}</span>
                    </div>
                </div>

                <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                    <h3 className="text-xl font-bold text-slate-800 mb-4">Student List</h3>
                    <div className="overflow-x-auto">
                        <table className="w-full text-left">
                            <thead>
                                <tr className="text-slate-400 border-b border-slate-100 text-sm">
                                    <th className="pb-3 font-medium w-1/4">Student</th>
                                    <th className="pb-3 font-medium w-1/3">Marks (Internal / Sessional)</th>
                                    <th className="pb-3 font-medium w-1/3">Attendance (Attended / Total)</th>
                                </tr>
                            </thead>
                            <tbody>
                                {students.map(st => {
                                    const filteredMarks = st.marks.filter(m => m.subject === subject);
                                    const filteredAtt = st.attendance.filter(a => a.subject === subject);
                                    
                                    if(filteredMarks.length === 0 && filteredAtt.length === 0) return null;

                                    return (
                                        <tr key={st.id} className="border-b border-slate-50 hover:bg-slate-50">
                                            <td className="py-4">
                                                <div className="font-medium text-slate-800">{st.full_name}</div>
                                                <div className="text-xs text-slate-500">{st.username} • Sem {st.semester}</div>
                                            </td>
                                            <td className="py-4">
                                                {filteredMarks.map(m => {
                                                    const key = `${st.id}_${m.id}`;
                                                    return (
                                                        <div key={key} className="flex items-center gap-2">
                                                            <input type="number" className="w-16 p-1 border rounded" value={markUpdate[key]?.internal || 0} onChange={e => setMarkUpdate({...markUpdate, [key]: {...markUpdate[key], internal: parseInt(e.target.value)}})} />
                                                            <input type="number" className="w-16 p-1 border rounded" value={markUpdate[key]?.sessional || 0} onChange={e => setMarkUpdate({...markUpdate, [key]: {...markUpdate[key], sessional: parseInt(e.target.value)}})} />
                                                            <button onClick={() => saveMark(st.id, m.id)} className="bg-blue-100 text-blue-600 hover:bg-blue-200 px-3 py-1 rounded-md text-sm font-medium transition-colors">Save</button>
                                                        </div>
                                                    )
                                                })}
                                            </td>
                                            <td className="py-4">
                                                {filteredAtt.map(a => {
                                                    const key = `${st.id}_${a.id}`;
                                                    return (
                                                        <div key={key} className="flex items-center gap-2">
                                                            <input type="number" className="w-16 p-1 border rounded" value={attUpdate[key]?.attended || 0} onChange={e => setAttUpdate({...attUpdate, [key]: {...attUpdate[key], attended: parseInt(e.target.value)}})} />
                                                            <span className="text-slate-400">/</span>
                                                            <input type="number" className="w-16 p-1 border rounded" value={attUpdate[key]?.total || 0} onChange={e => setAttUpdate({...attUpdate, [key]: {...attUpdate[key], total: parseInt(e.target.value)}})} />
                                                            <button onClick={() => saveAtt(st.id, a.id)} className="bg-green-100 text-green-600 hover:bg-green-200 px-3 py-1 rounded-md text-sm font-medium transition-colors">Save</button>
                                                        </div>
                                                    )
                                                })}
                                            </td>
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
}

function AdminDashboard({ user, token, onLogout }) {
    const [students, setStudents] = useState([]);
    const [teachers, setTeachers] = useState([]);
    const [view, setView] = useState('students');
    const [showModal, setShowModal] = useState(false);
    const [newStudent, setNewStudent] = useState({ username: '', password: '', full_name: '', branch: '', semester: 1 });
    const [newTeacher, setNewTeacher] = useState({ username: '', password: '', full_name: '', branch: '', subject: '' });
    
    const subjects = ["Data Structures", "Algorithms", "Database Systems", "Operating Systems", "Computer Networks", "Software Engineering", "Web Development", "Machine Learning"];

    const fetchData = async () => {
        const rs = await fetch('/admin/students', { headers: { Authorization: `Bearer ${token}` } });
        setStudents(await rs.json());
        const rt = await fetch('/admin/teachers', { headers: { Authorization: `Bearer ${token}` } });
        setTeachers(await rt.json());
    };

    useEffect(() => { fetchData(); }, [token, view]);

    const handleAddStudent = async (e) => {
        e.preventDefault();
        const r = await fetch('/admin/student', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body: JSON.stringify(newStudent)
        });
        if(r.ok) { setShowModal(false); fetchData(); }
        else alert('Error adding student');
    };

    const handleAddTeacher = async (e) => {
        e.preventDefault();
        const r = await fetch('/admin/teacher', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body: JSON.stringify(newTeacher)
        });
        if(r.ok) { setShowModal(false); fetchData(); }
        else alert('Error adding teacher');
    };

    const updateFee = async (studentId, feeId, paid) => {
        await fetch(`/admin/student/${studentId}/fee/${feeId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body: JSON.stringify({ paid_amount: paid })
        });
        fetchData();
    };

    return (
        <div className="min-h-screen bg-slate-50 font-outfit">
            <Navbar user={user} role="admin" onLogout={onLogout} />
            <div className="max-w-6xl mx-auto p-6 space-y-6">
                <div className="flex gap-4">
                    <button onClick={() => setView('students')} className={`px-6 py-3 rounded-xl font-semibold transition-all ${view==='students'?'bg-blue-600 text-white shadow-lg shadow-blue-200':'bg-white text-slate-600 border border-slate-200 hover:bg-slate-50'}`}>Manage Students</button>
                    <button onClick={() => setView('teachers')} className={`px-6 py-3 rounded-xl font-semibold transition-all ${view==='teachers'?'bg-blue-600 text-white shadow-lg shadow-blue-200':'bg-white text-slate-600 border border-slate-200 hover:bg-slate-50'}`}>Manage Teachers</button>
                    <button onClick={() => setShowModal(true)} className="ml-auto bg-slate-800 text-white px-6 py-3 rounded-xl font-semibold hover:bg-slate-700 transition-all shadow-lg">+ Add New {view === 'students' ? 'Student' : 'Teacher'}</button>
                </div>

                <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
                    {view === 'students' ? (
                        <table className="w-full text-left">
                            <thead>
                                <tr className="text-slate-400 border-b border-slate-100">
                                    <th className="pb-3 font-medium">Student Info</th>
                                    <th className="pb-3 font-medium">Branch/Sem</th>
                                    <th className="pb-3 font-medium">Fee Status</th>
                                    <th className="pb-3 font-medium">Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {students.map(st => (
                                    <tr key={st.id} className="border-b border-slate-50 hover:bg-slate-50">
                                        <td className="py-4">
                                            <div className="font-bold text-slate-800">{st.full_name}</div>
                                            <div className="text-sm text-slate-500">{st.username}</div>
                                        </td>
                                        <td className="py-4 text-slate-600">{st.branch} • Sem {st.semester}</td>
                                        <td className="py-4">
                                            {st.fees.map(f => (
                                                <div key={f.id} className="flex flex-col gap-1">
                                                    <span className={`text-xs px-2 py-1 rounded-md inline-block w-fit font-medium ${f.is_paid?'bg-green-100 text-green-700':'bg-orange-100 text-orange-700'}`}>
                                                        {f.is_paid ? 'Paid' : `Pending ₹${f.total_amount - f.paid_amount}`}
                                                    </span>
                                                </div>
                                            ))}
                                        </td>
                                        <td className="py-4">
                                            {st.fees.map(f => (
                                                !f.is_paid && <button key={f.id} onClick={() => {
                                                    const amt = prompt('Enter paid amount:', f.paid_amount);
                                                    if(amt !== null) updateFee(st.id, f.id, parseInt(amt));
                                                }} className="text-blue-600 text-sm font-medium hover:underline">Update Fee</button>
                                            ))}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    ) : (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {teachers.map(t => (
                                <div key={t.id} className="p-5 border border-slate-100 rounded-2xl hover:shadow-md transition-shadow">
                                    <div className="w-12 h-12 bg-indigo-100 text-indigo-600 rounded-full flex items-center justify-center text-xl font-bold mb-4">{t.full_name.charAt(0)}</div>
                                    <h3 className="font-bold text-slate-800 text-lg">{t.full_name}</h3>
                                    <p className="text-slate-500 text-sm mb-3">{t.username}</p>
                                    <div className="flex gap-2">
                                        <span className="bg-slate-100 text-slate-600 text-xs px-2 py-1 rounded-md font-medium">Faculty</span>
                                        {t.subject && <span className="bg-green-100 text-green-700 text-xs px-2 py-1 rounded-md font-medium">{t.subject}</span>}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>

                {showModal && (
                    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 animate-fade">
                        <div className="bg-white rounded-3xl p-8 w-full max-w-md shadow-2xl">
                            <h2 className="text-2xl font-bold mb-6 text-slate-800">Add New {view === 'students' ? 'Student' : 'Teacher'}</h2>
                            {view === 'students' ? (
                                <form onSubmit={handleAddStudent} className="space-y-4">
                                    <input placeholder="Full Name" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewStudent({...newStudent, full_name:e.target.value})}/>
                                    <input placeholder="Student ID (Username)" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewStudent({...newStudent, username:e.target.value})}/>
                                    <input type="password" placeholder="Password" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewStudent({...newStudent, password:e.target.value})}/>
                                    <input placeholder="Branch" className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewStudent({...newStudent, branch:e.target.value})}/>
                                    <input type="number" placeholder="Semester" className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewStudent({...newStudent, semester:parseInt(e.target.value)})}/>
                                    <div className="flex gap-3 pt-4">
                                        <button type="button" onClick={() => setShowModal(false)} className="flex-1 px-4 py-3 rounded-xl border border-slate-200 text-slate-600 font-medium hover:bg-slate-50">Cancel</button>
                                        <button type="submit" className="flex-1 px-4 py-3 rounded-xl bg-blue-600 text-white font-medium hover:bg-blue-700">Save Student</button>
                                    </div>
                                </form>
                            ) : (
                                <form onSubmit={handleAddTeacher} className="space-y-4">
                                    <input placeholder="Full Name" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewTeacher({...newTeacher, full_name:e.target.value})}/>
                                    <input placeholder="Username" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewTeacher({...newTeacher, username:e.target.value})}/>
                                    <input type="password" placeholder="Password" required className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewTeacher({...newTeacher, password:e.target.value})}/>
                                    <input placeholder="Department" className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none" onChange={e=>setNewTeacher({...newTeacher, branch:e.target.value})}/>
                                    <select className="w-full border border-slate-200 rounded-xl px-4 py-3 focus:ring-2 focus:ring-blue-500 focus:outline-none bg-white" required onChange={e=>setNewTeacher({...newTeacher, subject:e.target.value})}>
                                        <option value="">Select Assigned Subject</option>
                                        {subjects.map(s => <option key={s} value={s}>{s}</option>)}
                                    </select>
                                    <div className="flex gap-3 pt-4">
                                        <button type="button" onClick={() => setShowModal(false)} className="flex-1 px-4 py-3 rounded-xl border border-slate-200 text-slate-600 font-medium hover:bg-slate-50">Cancel</button>
                                        <button type="submit" className="flex-1 px-4 py-3 rounded-xl bg-blue-600 text-white font-medium hover:bg-blue-700">Save Teacher</button>
                                    </div>
                                </form>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

function App() {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(null);
    const [role, setRole] = useState(null);

    useEffect(() => {
        const t = localStorage.getItem('token');
        const r = localStorage.getItem('role');
        if (t && r) {
            fetch('/me', { headers: { Authorization: `Bearer ${t}` } })
                .then(res => {
                    if (res.ok) return res.json();
                    throw new Error('Invalid token');
                })
                .then(d => {
                    setUser(d); setToken(t); setRole(r);
                })
                .catch(() => {
                    localStorage.removeItem('token'); localStorage.removeItem('role');
                });
        }
    }, []);

    const handleLogin = (u, t, r) => { setUser(u); setToken(t); setRole(r); };
    const handleLogout = () => { localStorage.removeItem('token'); localStorage.removeItem('role'); setUser(null); setToken(null); setRole(null); };

    if (!user) return <LoginPage onLogin={handleLogin} />;
    if (role === 'student') return <StudentDashboard user={user} token={token} onLogout={handleLogout} />;
    if (role === 'teacher') return <TeacherDashboard user={user} token={token} onLogout={handleLogout} />;
    if (role === 'admin') return <AdminDashboard user={user} token={token} onLogout={handleLogout} />;
    return <div>Invalid role</div>;
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
"""

with open("c:/Users/palla/OneDrive/Desktop/sem4/cusat_portal/static/part1.html", "r", encoding="utf-8") as f:
    part1 = f.read()

# remove the closing tags from part1 to append part2
part1 = part1.replace("</script>\n</body>\n</html>", "")
part1 = part1.replace("</script></body></html>", "")

full_html = part1 + part2_jsx + "\n</script>\n</body>\n</html>"

with open("c:/Users/palla/OneDrive/Desktop/sem4/cusat_portal/static/index.html", "w", encoding="utf-8") as f:
    f.write(full_html)

print("Frontend HTML fully built!")
