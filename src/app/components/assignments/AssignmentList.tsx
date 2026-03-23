
import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '../ui/card';
import { Button } from '../ui/button';
import { FileText, Upload, CheckCircle } from 'lucide-react';
import { assignmentService } from '../../utils/assignment-services';

export const AssignmentList = ({ role, classroomId }: { role: string, classroomId: string }) => {
    const [assignments, setAssignments] = useState<any[]>([]);
    const [submissionStatus, setSubmissionStatus] = useState<Record<number, boolean>>({});
    const [loading, setLoading] = useState(true);

    // Mock student ID for demo if not provided via props/context
    const studentId = 3; 

    useEffect(() => {
        fetchAssignments();
    }, [classroomId]);

    const fetchAssignments = async () => {
        setLoading(true);
        const data = await assignmentService.getAssignments(classroomId);
        setAssignments(data);
        
        if (role === 'student' && data.length > 0) {
            const statusMap: Record<number, boolean> = {};
            for (const asg of data) {
                const submitted = await assignmentService.checkSubmission(asg.id, studentId);
                statusMap[asg.id] = submitted;
            }
            setSubmissionStatus(statusMap);
        }
        setLoading(false);
    };

    const handleFileUpload = async (asgId: number, file: File) => {
        const res = await assignmentService.submitAssignment(asgId, studentId, file);
        if (res.success) {
            alert("Submission successful!");
            // Requirement 7: Ensure frontend calls check API after submit
            const submitted = await assignmentService.checkSubmission(asgId, studentId);
            setSubmissionStatus(prev => ({ ...prev, [asgId]: submitted }));
        } else {
            alert("Submission failed: " + (res.error || "Unknown error"));
        }
    };

    if (loading) return <div className="text-center py-10">Loading assignments...</div>;

    return (
        <div className="space-y-4">
            <div className="flex justify-between items-center">
                <h3 className="text-xl font-semibold">Assignments</h3>
                {role === 'teacher' && <Button size="sm"><Upload className="w-4 h-4 mr-2" /> Upload New</Button>}
            </div>
            {assignments.length === 0 ? (
                <p className="text-gray-500 italic">No assignments found for this classroom.</p>
            ) : assignments.map(a => (
                <Card key={a.id}>
                    <CardContent className="flex justify-between items-center p-4">
                        <div className="flex items-center gap-3">
                            <FileText className="text-blue-500" />
                            <div>
                                <div className="font-medium">{a.title}</div>
                                {a.dueDate && <div className="text-sm text-gray-500">Due: {a.dueDate}</div>}
                            </div>
                        </div>
                        {role === 'student' && (
                            <div className="flex items-center gap-2">
                                {submissionStatus[a.id] ? (
                                    <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200 flex items-center gap-1">
                                        <CheckCircle className="w-3 h-3" /> Submitted
                                    </Badge>
                                ) : (
                                    <div className="flex items-center gap-2">
                                        <input
                                            type="file"
                                            id={`upload-${a.id}`}
                                            className="hidden"
                                            onChange={(e) => {
                                                if (e.target.files?.[0]) {
                                                    handleFileUpload(a.id, e.target.files[0]);
                                                }
                                            }}
                                        />
                                        <Button size="sm" onClick={() => document.getElementById(`upload-${a.id}`)?.click()}>
                                            <Upload className="w-4 h-4 mr-2" /> Submit Worksheet
                                        </Button>
                                    </div>
                                )}
                            </div>
                        )}
                        {role === 'teacher' && (
                            <Button variant="outline" size="sm">View Submissions</Button>
                        )}
                    </CardContent>
                </Card>
            ))}
        </div>
    );
};

// Simple Badge component if not imported from UI
const Badge = ({ children, className, variant }: any) => (
    <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${className}`}>
        {children}
    </span>
);
