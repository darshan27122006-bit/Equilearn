
const getAuthHeader = () => ({
    'Authorization': `Bearer ${localStorage.getItem('token')}`
});

export const assignmentService = {
    getAssignments: async (classroomId: string) => {
        try {
            const res = await fetch(`/api/assignments?classroom_id=${classroomId}`, {
                headers: getAuthHeader()
            });
            if (res.ok) return await res.json();
            return [];
        } catch (e) {
            console.error("Error fetching assignments:", e);
            return [];
        }
    },

    submitAssignment: async (assignmentId: number, studentId: number, file: File) => {
        try {
            const formData = new FormData();
            formData.append('assignment_id', assignmentId.toString());
            formData.append('student_id', studentId.toString());
            formData.append('file', file);

            const res = await fetch('/api/submissions', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                    // FormData handles Content-Type automatically
                },
                body: formData
            });
            return await res.json();
        } catch (e) {
            console.error("Error submitting assignment:", e);
            return { success: false, error: "Network error" };
        }
    },

    checkSubmission: async (assignmentId: number, studentId: number) => {
        try {
            const res = await fetch(`/api/submissions/check?assignment_id=${assignmentId}&student_id=${studentId}`, {
                headers: getAuthHeader()
            });
            if (res.ok) {
                const data = await res.json();
                return data.submitted;
            }
            return false;
        } catch (e) {
            console.error("Error checking submission:", e);
            return false;
        }
    }
};
