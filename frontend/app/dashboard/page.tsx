'use client'

import { useState, useEffect } from 'react'
import { useAuth } from '@/lib/auth'
import { apiClient } from '@/lib/api'
import Link from 'next/link'
import { useRouter } from 'next/navigation'

export default function DashboardPage() {
  const router = useRouter()
  const { isAuthenticated, isLoading, user, logout } = useAuth()
  const [overview, setOverview] = useState<any>(null)
  const [loadingOverview, setLoadingOverview] = useState(true)
  const [projects, setProjects] = useState<any[]>([])

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push('/auth/login')
    }
  }, [isAuthenticated, isLoading, router])

  useEffect(() => {
    if (!isAuthenticated) return

    const loadData = async () => {
      try {
        const [overviewRes, projectsRes] = await Promise.all([
          apiClient.getDashboardOverview(),
          apiClient.getProjects(),
        ])
        setOverview(overviewRes.data)
        setProjects(projectsRes.data)
      } catch (err) {
        console.error('Failed to load dashboard:', err)
      } finally {
        setLoadingOverview(false)
      }
    }

    loadData()
  }, [isAuthenticated])

  if (isLoading || loadingOverview) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">PromptIQ Dashboard</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-700">Welcome, {user?.name}</span>
            <button
              onClick={logout}
              className="px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              Logout
            </button>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Overview Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Overall Score</p>
            <p className="text-4xl font-bold text-blue-600">
              {overview?.overall_score ?? 'N/A'}
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Total Sessions</p>
            <p className="text-4xl font-bold text-indigo-600">{overview?.total_sessions ?? 0}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Total Prompts</p>
            <p className="text-4xl font-bold text-purple-600">{overview?.total_prompts ?? 0}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <p className="text-gray-600 text-sm">Weekly Improvement</p>
            <p className="text-4xl font-bold text-green-600">
              {overview?.weekly_improvement ? `+${overview.weekly_improvement}%` : 'N/A'}
            </p>
          </div>
        </div>

        {/* Projects */}
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
            <h2 className="text-2xl font-bold text-gray-900">Your Projects</h2>
            <Link
              href="/onboarding"
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              New Project
            </Link>
          </div>
          <div className="divide-y">
            {projects.length === 0 ? (
              <div className="px-6 py-8 text-center text-gray-500">
                <p>No projects yet. Create one to get started!</p>
              </div>
            ) : (
              projects.map((project) => (
                <div
                  key={project.id}
                  className="px-6 py-4 hover:bg-gray-50 cursor-pointer transition"
                  onClick={() => router.push(`/chat/${project.id}`)}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold text-gray-900">{project.role}</h3>
                      <p className="text-gray-600 text-sm mt-1">{project.project_description}</p>
                    </div>
                    <span className="text-xs px-2 py-1 bg-blue-100 text-blue-700 rounded">
                      Click to chat
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Insights Section */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">✓ Strengths</h3>
            <ul className="space-y-2 text-sm text-gray-700">
              <li>• Clear task definitions in prompts</li>
              <li>• Good context provision</li>
              <li>• Consistent engagement</li>
            </ul>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">✗ Areas for Improvement</h3>
            <ul className="space-y-2 text-sm text-gray-700">
              <li>• Include more code examples</li>
              <li>• Add error logs when facing issues</li>
              <li>• Ask clarification questions upfront</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
