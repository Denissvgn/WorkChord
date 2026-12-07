# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [admin_read](modules/admin_read.md)
2. [agent_contract](modules/agent_contract.md)
3. [agent_key_file](modules/agent_key_file.md)
4. [autonomy_canonical](modules/autonomy_canonical.md)
5. [autonomy___init__](modules/autonomy___init__.md)
6. [loader](modules/loader.md)
7. [postgresql___init__](modules/postgresql___init__.md)
8. [topology](modules/topology.md)
9. [execution_mode](modules/execution_mode.md)
10. [signing](modules/signing.md)
11. [charter](modules/charter.md)
12. [contracts___init__](modules/contracts___init__.md)
13. [evidence](modules/evidence.md)
14. [leases](modules/leases.md)
15. [orchestration](modules/orchestration.md)
16. [preflight](modules/preflight.md)
17. [providers](modules/providers.md)
18. [status](modules/status.md)
19. [handoff](modules/handoff.md)
20. [build_identity](modules/build_identity.md)
21. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
22. [acceptance_artifacts](modules/acceptance_artifacts.md)
23. [ci_scope](modules/ci_scope.md)
24. [agent_preflight](modules/agent_preflight.md)
25. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
26. [iteration_ci](modules/iteration_ci.md)
27. [iteration_hook_process](modules/iteration_hook_process.md)
28. [iteration_profiles](modules/iteration_profiles.md)
29. [iteration_hooks](modules/iteration_hooks.md)
30. [iteration_watch](modules/iteration_watch.md)
31. [cli_server_acceptance](modules/cli_server_acceptance.md)
32. [commands](modules/commands.md)
33. [database_config](modules/database_config.md)
34. [database_migration_manifest](modules/database_migration_manifest.md)
35. [database_migration_cutover](modules/database_migration_cutover.md)
36. [cli_cutover](modules/cli_cutover.md)
37. [database_migration_closeout](modules/database_migration_closeout.md)
38. [cli_closeout](modules/cli_closeout.md)
39. [project_identity](modules/project_identity.md)
40. [allocation_identity](modules/allocation_identity.md)
41. [demo_mode](modules/demo_mode.md)
42. [config](modules/config.md)
43. [authority](modules/authority.md)
44. [local_admin_code](modules/local_admin_code.md)
45. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
46. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
47. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
48. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
49. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
50. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
51. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
52. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
53. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
54. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
55. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
56. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
57. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
58. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
59. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
60. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
61. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
62. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
63. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
64. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
65. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
66. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
67. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
68. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
69. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
70. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
71. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
72. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
73. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
74. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
75. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
76. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
77. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
78. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
79. [20261128_0036_reviewed_task_version](modules/20261128_0036_reviewed_task_version.md)
80. [20261202_0036_iteration_closure](modules/20261202_0036_iteration_closure.md)
81. [20261202_0040_release_move_archive](modules/20261202_0040_release_move_archive.md)
82. [20261202_0041_release_deployments](modules/20261202_0041_release_deployments.md)
83. [20261202_0042_assignment_harness_sessions](modules/20261202_0042_assignment_harness_sessions.md)
84. [20261202_0043_run_harness_sessions](modules/20261202_0043_run_harness_sessions.md)
85. [20261202_0045_project_github_repositories](modules/20261202_0045_project_github_repositories.md)
86. [20261202_0046_task_merge_approvals](modules/20261202_0046_task_merge_approvals.md)
87. [20261202_0047_iteration_merge_policy](modules/20261202_0047_iteration_merge_policy.md)
88. [20261206_0048_model_cards](modules/20261206_0048_model_cards.md)
89. [20261206_0049_workspace_admin_grants](modules/20261206_0049_workspace_admin_grants.md)
90. [20261206_0050_admin_step_up](modules/20261206_0050_admin_step_up.md)
91. [20261206_0051_admin_key_usage](modules/20261206_0051_admin_key_usage.md)
92. [query_limits](modules/query_limits.md)
93. [refusal_next_steps](modules/refusal_next_steps.md)
94. [runtime_telemetry](modules/runtime_telemetry.md)
95. [database_runtime](modules/database_runtime.md)
96. [app_maintenance](modules/app_maintenance.md)
97. [mutation_versions](modules/mutation_versions.md)
98. [schemas_agent_planning](modules/schemas_agent_planning.md)
99. [agent_skill_bundle](modules/agent_skill_bundle.md)
100. [schemas_autonomy](modules/schemas_autonomy.md)
101. [schemas_common](modules/schemas_common.md)
102. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
103. [delivery_metrics](modules/delivery_metrics.md)
104. [schemas_execution_usage](modules/schemas_execution_usage.md)
105. [import_review](modules/import_review.md)
106. [schemas_intake](modules/schemas_intake.md)
107. [schemas_label](modules/schemas_label.md)
108. [schemas_maintenance](modules/schemas_maintenance.md)
109. [manual_provenance](modules/manual_provenance.md)
110. [schemas_network_access](modules/schemas_network_access.md)
111. [schemas_agent_connect](modules/schemas_agent_connect.md)
112. [agent_team_setup](modules/agent_team_setup.md)
113. [schemas_plan_share](modules/schemas_plan_share.md)
114. [planning_inputs](modules/planning_inputs.md)
115. [schemas_calendar](modules/schemas_calendar.md)
116. [schemas_review_evidence](modules/schemas_review_evidence.md)
117. [schemas_saved_view](modules/schemas_saved_view.md)
118. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
119. [schemas_session](modules/schemas_session.md)
120. [snapshot](modules/snapshot.md)
121. [schemas_system_settings](modules/schemas_system_settings.md)
122. [schemas_email_settings](modules/schemas_email_settings.md)
123. [schemas_task_domain](modules/schemas_task_domain.md)
124. [schemas_task_replacement](modules/schemas_task_replacement.md)
125. [task_routing](modules/task_routing.md)
126. [schemas_task_brief](modules/schemas_task_brief.md)
127. [schemas_llm](modules/schemas_llm.md)
128. [schemas_team](modules/schemas_team.md)
129. [schemas_template](modules/schemas_template.md)
130. [schemas_time_entry](modules/schemas_time_entry.md)
131. [time_report](modules/time_report.md)
132. [schemas_work_metrics](modules/schemas_work_metrics.md)
133. [schemas_iteration](modules/schemas_iteration.md)
134. [schemas_project](modules/schemas_project.md)
135. [schemas_release](modules/schemas_release.md)
136. [security](modules/security.md)
137. [server_features](modules/server_features.md)
138. [agent_routing_policy](modules/agent_routing_policy.md)
139. [agent_routing](modules/agent_routing.md)
140. [schemas_model_card](modules/schemas_model_card.md)
141. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
142. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
143. [agent_routing_rollout](modules/agent_routing_rollout.md)
144. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
145. [agent_team_credentials](modules/agent_team_credentials.md)
146. [bounded_scope_reads](modules/bounded_scope_reads.md)
147. [import_review_service](modules/import_review_service.md)
148. [language_service](modules/language_service.md)
149. [services_network_access](modules/services_network_access.md)
150. [routers_agent_connect](modules/routers_agent_connect.md)
151. [plan_checkpoints](modules/plan_checkpoints.md)
152. [planning_input_context](modules/planning_input_context.md)
153. [planning_issues](modules/planning_issues.md)
154. [scheduling_rules_service](modules/scheduling_rules_service.md)
155. [upgrade_service](modules/upgrade_service.md)
156. [upgrade](modules/upgrade.md)
157. [settings_read](modules/settings_read.md)
158. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
159. [sql_semantics](modules/sql_semantics.md)
160. [exceptions](modules/exceptions.md)
161. [github_links](modules/github_links.md)
162. [schemas_github](modules/schemas_github.md)
163. [public_origin](modules/public_origin.md)
164. [text_similarity](modules/text_similarity.md)
165. [time](modules/time.md)
166. [observability](modules/observability.md)
167. [app_database](modules/app_database.md)
168. [models_autonomy](modules/models_autonomy.md)
169. [models_calendar](modules/models_calendar.md)
170. [models_capacity](modules/models_capacity.md)
171. [models_database_migration](modules/models_database_migration.md)
172. [models_delivery_dependency](modules/models_delivery_dependency.md)
173. [models_discussion](modules/models_discussion.md)
174. [models_execution_usage](modules/models_execution_usage.md)
175. [models_external_link](modules/models_external_link.md)
176. [models_github](modules/models_github.md)
177. [models_identity](modules/models_identity.md)
178. [models_iteration](modules/models_iteration.md)
179. [models_label](modules/models_label.md)
180. [models_maintenance](modules/models_maintenance.md)
181. [native_connection](modules/native_connection.md)
182. [models_outbound_webhook](modules/models_outbound_webhook.md)
183. [models_plan_share](modules/models_plan_share.md)
184. [models_release](modules/models_release.md)
185. [models_project](modules/models_project.md)
186. [models_request_source](modules/models_request_source.md)
187. [models_routing_calibration](modules/models_routing_calibration.md)
188. [models_routing_qualification](modules/models_routing_qualification.md)
189. [models_runtime_observation](modules/models_runtime_observation.md)
190. [models_saved_view](modules/models_saved_view.md)
191. [models_system_settings](modules/models_system_settings.md)
192. [models_task](modules/models_task.md)
193. [recovery](modules/recovery.md)
194. [models_task_brief](modules/models_task_brief.md)
195. [task_merge_approval](modules/task_merge_approval.md)
196. [models_task_postponement](modules/models_task_postponement.md)
197. [models_task_replacement](modules/models_task_replacement.md)
198. [task_status_log](modules/task_status_log.md)
199. [team_member](modules/team_member.md)
200. [models_agent](modules/models_agent.md)
201. [delivery_observation](modules/delivery_observation.md)
202. [models_model_card](modules/models_model_card.md)
203. [task_acceptance](modules/task_acceptance.md)
204. [models_template](modules/models_template.md)
205. [models_time_entry](modules/models_time_entry.md)
206. [models_triage](modules/models_triage.md)
207. [user_session](modules/user_session.md)
208. [models___init__](modules/models___init__.md)
209. [catalog](modules/catalog.md)
210. [database_migration_canonical](modules/database_migration_canonical.md)
211. [source](modules/source.md)
212. [transfer](modules/transfer.md)
213. [cli_database_migration](modules/cli_database_migration.md)
214. [database_migration___init__](modules/database_migration___init__.md)
215. [migrations_env](modules/migrations_env.md)
216. [accepted_prerequisites](modules/accepted_prerequisites.md)
217. [admin_elevation](modules/admin_elevation.md)
218. [admin_key_usage](modules/admin_key_usage.md)
219. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
220. [calendar_rules](modules/calendar_rules.md)
221. [calendar_service](modules/calendar_service.md)
222. [calendars](modules/calendars.md)
223. [capacity_adjustments](modules/capacity_adjustments.md)
224. [capacity_service](modules/capacity_service.md)
225. [routers_capacity](modules/routers_capacity.md)
226. [delivery_dependency_service](modules/delivery_dependency_service.md)
227. [delivery_merge_gate](modules/delivery_merge_gate.md)
228. [delivery_metrics_service](modules/delivery_metrics_service.md)
229. [dependency_order](modules/dependency_order.md)
230. [discussion_service](modules/discussion_service.md)
231. [execution_planning_window](modules/execution_planning_window.md)
232. [allocation_removal](modules/allocation_removal.md)
233. [identity_service](modules/identity_service.md)
234. [import_planning_service](modules/import_planning_service.md)
235. [iteration_date_move](modules/iteration_date_move.md)
236. [iteration_service](modules/iteration_service.md)
237. [iterations](modules/iterations.md)
238. [label_service](modules/label_service.md)
239. [labels](modules/labels.md)
240. [manual_provenance_service](modules/manual_provenance_service.md)
241. [native_session_service](modules/native_session_service.md)
242. [release_deployment_service](modules/release_deployment_service.md)
243. [saved_view_service](modules/saved_view_service.md)
244. [session_service](modules/session_service.md)
245. [http_authority](modules/http_authority.md)
246. [routers_identity](modules/routers_identity.md)
247. [saved_views](modules/saved_views.md)
248. [routers_session](modules/routers_session.md)
249. [task_context_revision_service](modules/task_context_revision_service.md)
250. [task_display_state](modules/task_display_state.md)
251. [task_hierarchy_service](modules/task_hierarchy_service.md)
252. [task_postponement_service](modules/task_postponement_service.md)
253. [task_reactivation_service](modules/task_reactivation_service.md)
254. [task_recovery_service](modules/task_recovery_service.md)
255. [task_review_projection](modules/task_review_projection.md)
256. [task_brief_service](modules/task_brief_service.md)
257. [task_domain_service](modules/task_domain_service.md)
258. [task_replacement_service](modules/task_replacement_service.md)
259. [task_root_blocker_service](modules/task_root_blocker_service.md)
260. [task_routing_service](modules/task_routing_service.md)
261. [task_timeline_service](modules/task_timeline_service.md)
262. [team_service](modules/team_service.md)
263. [routers_team](modules/routers_team.md)
264. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
265. [snapshot_service](modules/snapshot_service.md)
266. [plan_share_service](modules/plan_share_service.md)
267. [plan_shares](modules/plan_shares.md)
268. [template_service](modules/template_service.md)
269. [templates](modules/templates.md)
270. [time_entry_service](modules/time_entry_service.md)
271. [time_report_service](modules/time_report_service.md)
272. [services_work_metrics](modules/services_work_metrics.md)
273. [capacity_transfers](modules/capacity_transfers.md)
274. [import_parser](modules/import_parser.md)
275. [url_policy](modules/url_policy.md)
276. [schemas_external_link](modules/schemas_external_link.md)
277. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
278. [schemas_request_source](modules/schemas_request_source.md)
279. [review_provenance](modules/review_provenance.md)
280. [system_settings_service](modules/system_settings_service.md)
281. [routers_system_settings](modules/routers_system_settings.md)
282. [email_settings_service](modules/email_settings_service.md)
283. [routers_email_settings](modules/routers_email_settings.md)
284. [notification_service](modules/notification_service.md)
285. [outbound_webhook_service](modules/outbound_webhook_service.md)
286. [worker](modules/worker.md)
287. [outbound_webhooks](modules/outbound_webhooks.md)
288. [external_link_service](modules/external_link_service.md)
289. [github_status_service](modules/github_status_service.md)
290. [github_reconciliation_service](modules/github_reconciliation_service.md)
291. [request_source_service](modules/request_source_service.md)
292. [request_sources](modules/request_sources.md)
293. [project_service](modules/project_service.md)
294. [task_status_service](modules/task_status_service.md)
295. [source_link_policy](modules/source_link_policy.md)
296. [schemas_task](modules/schemas_task.md)
297. [schemas_gantt](modules/schemas_gantt.md)
298. [schemas_task_postponement](modules/schemas_task_postponement.md)
299. [task_detail](modules/task_detail.md)
300. [schemas_triage](modules/schemas_triage.md)
301. [schemas___init__](modules/schemas___init__.md)
302. [schemas_agent](modules/schemas_agent.md)
303. [agent_run_read](modules/agent_run_read.md)
304. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
305. [agent_readiness](modules/agent_readiness.md)
306. [agent_definition_gaps](modules/agent_definition_gaps.md)
307. [llm_service](modules/llm_service.md)
308. [merge_approval_service](modules/merge_approval_service.md)
309. [runtime_observation_service](modules/runtime_observation_service.md)
310. [task_detail_service](modules/task_detail_service.md)
311. [task_import_service](modules/task_import_service.md)
312. [task_service](modules/task_service.md)
313. [export](modules/export.md)
314. [snapshots](modules/snapshots.md)
315. [agent_routing_observability](modules/agent_routing_observability.md)
316. [agent_service](modules/agent_service.md)
317. [iteration_publish](modules/iteration_publish.md)
318. [iteration_dispatch](modules/iteration_dispatch.md)
319. [iteration_release](modules/iteration_release.md)
320. [iteration_review](modules/iteration_review.md)
321. [iteration_supervisor](modules/iteration_supervisor.md)
322. [agent_skill_bundles](modules/agent_skill_bundles.md)
323. [agent_dispatchability](modules/agent_dispatchability.md)
324. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
325. [agent_routing_service](modules/agent_routing_service.md)
326. [agent_team_setup_service](modules/agent_team_setup_service.md)
327. [demo_workspace](modules/demo_workspace.md)
328. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
329. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
330. [execution_reconciliation](modules/execution_reconciliation.md)
331. [execution_usage_service](modules/execution_usage_service.md)
332. [routers_task_domain](modules/routers_task_domain.md)
333. [delivery_dependencies](modules/delivery_dependencies.md)
334. [routers_discussion](modules/routers_discussion.md)
335. [time_entries](modules/time_entries.md)
336. [agent_run_read_service](modules/agent_run_read_service.md)
337. [github_status_automation_service](modules/github_status_automation_service.md)
338. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
339. [maintenance_window_service](modules/maintenance_window_service.md)
340. [maintenance_windows](modules/maintenance_windows.md)
341. [model_card_service](modules/model_card_service.md)
342. [release_service](modules/release_service.md)
343. [projects](modules/projects.md)
344. [project_github_repository_service](modules/project_github_repository_service.md)
345. [services_review_evidence](modules/services_review_evidence.md)
346. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
347. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
348. [scheduler_service](modules/scheduler_service.md)
349. [routers_gantt](modules/routers_gantt.md)
350. [routers_llm](modules/routers_llm.md)
351. [agent_planning_service](modules/agent_planning_service.md)
352. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
353. [retained_planning_output](modules/retained_planning_output.md)
354. [triage_service](modules/triage_service.md)
355. [routers_triage](modules/routers_triage.md)
356. [agent_work_service](modules/agent_work_service.md)
357. [mcp_agent_tools](modules/mcp_agent_tools.md)
358. [mcp_server](modules/mcp_server.md)
359. [routers_agent](modules/routers_agent.md)
360. [routers_agent_planning](modules/routers_agent_planning.md)
361. [agent_catalog](modules/agent_catalog.md)
362. [github_webhook_service](modules/github_webhook_service.md)
363. [routers_github](modules/routers_github.md)
364. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
365. [tasks](modules/tasks.md)
366. [web_intake_service](modules/web_intake_service.md)
367. [routers_intake](modules/routers_intake.md)
368. [app_main](modules/app_main.md)
369. [routers___init__](modules/routers___init__.md)
370. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
371. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
372. [test_server_acceptance](modules/test_server_acceptance.md)
373. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
374. [test_work_package_service](modules/test_work_package_service.md)
375. [test_database_configuration](modules/test_database_configuration.md)
376. [test_deployment_topology](modules/test_deployment_topology.md)
377. [test_observability](modules/test_observability.md)
378. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
379. [test_query_boundaries](modules/test_query_boundaries.md)
380. [test_runtime_policy](modules/test_runtime_policy.md)
381. [test_schema_behavior](modules/test_schema_behavior.md)
382. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
383. [test_cutover_evidence](modules/test_cutover_evidence.md)
384. [test_documentation_boundary](modules/test_documentation_boundary.md)
385. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
386. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
387. [test_source_preflight](modules/test_source_preflight.md)
388. [test_transfer_catalog](modules/test_transfer_catalog.md)
389. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
390. [0001_wave0_probe](modules/0001_wave0_probe.md)
391. [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md)
392. [test_admin_step_up_migration](modules/test_admin_step_up_migration.md)
393. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
394. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
395. [test_initial_schema](modules/test_initial_schema.md)
396. [test_model_cards_migration](modules/test_model_cards_migration.md)
397. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
398. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
399. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
400. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
401. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
402. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
403. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
404. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
405. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
406. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
407. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
408. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
409. [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md)
410. [test_android_cleanup](modules/test_android_cleanup.md)
411. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
412. [test_load_tooling](modules/test_load_tooling.md)
413. [test_local_baseline](modules/test_local_baseline.md)
414. [test_routing_evidence](modules/test_routing_evidence.md)
415. [support_database](modules/support_database.md)
416. [database_shards](modules/database_shards.md)
417. [delivery](modules/delivery.md)
418. [factories](modules/factories.md)
419. [faults](modules/faults.md)
420. [iteration_cli_child](modules/iteration_cli_child.md)
421. [legacy_iteration](modules/legacy_iteration.md)
422. [test_allocation_identity](modules/test_allocation_identity.md)
423. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
424. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
425. [test_profile_identity](modules/test_profile_identity.md)
426. [merge](modules/merge.md)
427. [runtime_peer](modules/runtime_peer.md)
428. [schema](modules/schema.md)
429. [support___init__](modules/support___init__.md)
430. [conftest](modules/conftest.md)
431. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
432. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
433. [test_project_identity](modules/test_project_identity.md)
434. [test_project_identity_scope](modules/test_project_identity_scope.md)
435. [test_populated_history_migration](modules/test_populated_history_migration.md)
436. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
437. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
438. [transactions](modules/transactions.md)
439. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
440. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
441. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
442. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
443. [test_agent_routing_data](modules/test_agent_routing_data.md)
444. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
445. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
446. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
447. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
448. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
449. [test_agent_routing_service](modules/test_agent_routing_service.md)
450. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
451. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
452. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
453. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
454. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
455. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
456. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
457. [test_authority_migrations](modules/test_authority_migrations.md)
458. [test_capacity_contract](modules/test_capacity_contract.md)
459. [test_client_contract](modules/test_client_contract.md)
460. [test_database_harness](modules/test_database_harness.md)
461. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
462. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
463. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
464. [test_agent_team_setup](modules/test_agent_team_setup.md)
465. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
466. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
467. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
468. [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md)
469. [test_analytics_scopes](modules/test_analytics_scopes.md)
470. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
471. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
472. [test_demo_workspace](modules/test_demo_workspace.md)
473. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
474. [test_deployment_configuration](modules/test_deployment_configuration.md)
475. [test_deployment_record](modules/test_deployment_record.md)
476. [test_discovery_routes](modules/test_discovery_routes.md)
477. [test_effective_deferral](modules/test_effective_deferral.md)
478. [test_execution_usage](modules/test_execution_usage.md)
479. [test_execution_working_dates](modules/test_execution_working_dates.md)
480. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
481. [test_github_reconciliation](modules/test_github_reconciliation.md)
482. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
483. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
484. [test_github_release_publication](modules/test_github_release_publication.md)
485. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
486. [test_intake_source_link](modules/test_intake_source_link.md)
487. [test_iteration_hooks](modules/test_iteration_hooks.md)
488. [test_iteration_profiles](modules/test_iteration_profiles.md)
489. [test_iteration_publish](modules/test_iteration_publish.md)
490. [test_iteration_release](modules/test_iteration_release.md)
491. [test_iteration_review](modules/test_iteration_review.md)
492. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
493. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
494. [test_iteration_watch](modules/test_iteration_watch.md)
495. [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md)
496. [test_managed_authority](modules/test_managed_authority.md)
497. [test_admin_step_up](modules/test_admin_step_up.md)
498. [test_agent_admin_read](modules/test_agent_admin_read.md)
499. [test_agent_admin_read_mcp](modules/test_agent_admin_read_mcp.md)
500. [test_agent_admin_session](modules/test_agent_admin_session.md)
501. [test_allocation_recovery](modules/test_allocation_recovery.md)
502. [test_assignment_paging](modules/test_assignment_paging.md)
503. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
504. [test_closed_acceptance_record](modules/test_closed_acceptance_record.md)
505. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
506. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
507. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
508. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
509. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
510. [test_metric_matches](modules/test_metric_matches.md)
511. [test_mobile_contract](modules/test_mobile_contract.md)
512. [test_model_card_explorer_converter](modules/test_model_card_explorer_converter.md)
513. [test_model_cards](modules/test_model_cards.md)
514. [test_model_cards_rules](modules/test_model_cards_rules.md)
515. [test_mutation_versions](modules/test_mutation_versions.md)
516. [test_native_connections](modules/test_native_connections.md)
517. [test_network_access](modules/test_network_access.md)
518. [test_observer_sessions](modules/test_observer_sessions.md)
519. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
520. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
521. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
522. [test_person_run_reads](modules/test_person_run_reads.md)
523. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
524. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
525. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
526. [test_plan_shares](modules/test_plan_shares.md)
527. [test_planning_input_context](modules/test_planning_input_context.md)
528. [test_planning_issues](modules/test_planning_issues.md)
529. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
530. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
531. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
532. [test_process_roles](modules/test_process_roles.md)
533. [test_profile_capacity](modules/test_profile_capacity.md)
534. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
535. [test_agent_dispatchability](modules/test_agent_dispatchability.md)
536. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
537. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
538. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
539. [test_project_review_policy](modules/test_project_review_policy.md)
540. [test_project_working_timezone](modules/test_project_working_timezone.md)
541. [test_public_origin](modules/test_public_origin.md)
542. [test_readiness_detail](modules/test_readiness_detail.md)
543. [test_record_release_deployment](modules/test_record_release_deployment.md)
544. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
545. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
546. [test_release_deployments](modules/test_release_deployments.md)
547. [test_release_move_archive](modules/test_release_move_archive.md)
548. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
549. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
550. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
551. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
552. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
553. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
554. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
555. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
556. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
557. [test_runtime_observations](modules/test_runtime_observations.md)
558. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
559. [test_saved_view_service](modules/test_saved_view_service.md)
560. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
561. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
562. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
563. [test_maintenance_window](modules/test_maintenance_window.md)
564. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
565. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
566. [test_schedule_preview_allocation](modules/test_schedule_preview_allocation.md)
567. [test_schedule_working_date](modules/test_schedule_working_date.md)
568. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
569. [test_server_features](modules/test_server_features.md)
570. [test_settings_read_access](modules/test_settings_read_access.md)
571. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
572. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
573. [test_start_on_accepted_prerequisite](modules/test_start_on_accepted_prerequisite.md)
574. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
575. [test_task_domain](modules/test_task_domain.md)
576. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
577. [test_delivery_metrics](modules/test_delivery_metrics.md)
578. [test_human_work_queries](modules/test_human_work_queries.md)
579. [test_task_discussion](modules/test_task_discussion.md)
580. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
581. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
582. [test_task_pagination](modules/test_task_pagination.md)
583. [test_task_postponement](modules/test_task_postponement.md)
584. [test_planning_read_models](modules/test_planning_read_models.md)
585. [test_task_reactivation](modules/test_task_reactivation.md)
586. [test_task_root_blocker](modules/test_task_root_blocker.md)
587. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
588. [test_task_supersession](modules/test_task_supersession.md)
589. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
590. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
591. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
592. [test_review_provenance](modules/test_review_provenance.md)
593. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
594. [test_capacity_transfers](modules/test_capacity_transfers.md)
595. [test_current_workload_transport](modules/test_current_workload_transport.md)
596. [test_iteration_date_move](modules/test_iteration_date_move.md)
597. [test_iteration_closure](modules/test_iteration_closure.md)
598. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
599. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
600. [test_routing_preview_size](modules/test_routing_preview_size.md)
601. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
602. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
603. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
604. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
605. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
606. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
607. [test_execution_planning_window](modules/test_execution_planning_window.md)
608. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
609. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
610. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
611. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
612. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
613. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
614. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
615. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
616. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
617. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
618. [test_task_replacement](modules/test_task_replacement.md)
619. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
620. [test_team_topology_read](modules/test_team_topology_read.md)
621. [test_terminal_task_states](modules/test_terminal_task_states.md)
622. [test_time_entries](modules/test_time_entries.md)
623. [test_time_reports](modules/test_time_reports.md)
624. [test_triage_required_fields](modules/test_triage_required_fields.md)
625. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
626. [test_unused_allocation](modules/test_unused_allocation.md)
627. [test_verification_preview_history](modules/test_verification_preview_history.md)
628. [test_verifier_presence](modules/test_verifier_presence.md)
629. [test_work_correctness](modules/test_work_correctness.md)
630. [test_work_delivery_links](modules/test_work_delivery_links.md)
631. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
632. [test_workspace_admin_authority](modules/test_workspace_admin_authority.md)
633. [test_admin_key_break_glass](modules/test_admin_key_break_glass.md)
634. [test_principal_roles_listing](modules/test_principal_roles_listing.md)
635. [role_lifecycle_example](modules/role_lifecycle_example.md)
636. [single-page-toolbar](modules/single-page-toolbar.md)
637. [eslint.config](modules/eslint.config.md)
638. [check-bundle-budget](modules/check-bundle-budget.md)
639. [check-query-feedback](modules/check-query-feedback.md)
640. [check-tailwind-classes](modules/check-tailwind-classes.md)
641. [check-task-selection-layout](modules/check-task-selection-layout.md)
642. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
643. [find-unused-exports](modules/find-unused-exports.md)
644. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
645. [Checkbox](modules/Checkbox.md)
646. [CollapsibleSection](modules/CollapsibleSection.md)
647. [DisabledReason](modules/DisabledReason.md)
648. [Input](modules/Input.md)
649. [Input.test](modules/Input.test.md)
650. [Select](modules/Select.md)
651. [Textarea](modules/Textarea.md)
652. [buttonStyles](modules/buttonStyles.md)
653. [Button](modules/Button.md)
654. [Button.test](modules/Button.test.md)
655. [ButtonLink](modules/ButtonLink.md)
656. [ButtonLink.test](modules/ButtonLink.test.md)
657. [dialogLayer](modules/dialogLayer.md)
658. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
659. [formControlLabels.test](modules/formControlLabels.test.md)
660. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
661. [leaveGuardBypass](modules/leaveGuardBypass.md)
662. [LiveWindowStatus](modules/LiveWindowStatus.md)
663. [WorkFreshness](modules/WorkFreshness.md)
664. [toast](modules/toast.md)
665. [ToastProvider](modules/ToastProvider.md)
666. [ToastProvider.test](modules/ToastProvider.test.md)
667. [unscheduledReason](modules/unscheduledReason.md)
668. [UnscheduledTasks](modules/UnscheduledTasks.md)
669. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
670. [LabelChip](modules/LabelChip.md)
671. [BrandMark](modules/BrandMark.md)
672. [ScopePicker](modules/ScopePicker.md)
673. [commandMenuEvents](modules/commandMenuEvents.md)
674. [setupGuideEvents](modules/setupGuideEvents.md)
675. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
676. [projectPortfolio](modules/projectPortfolio.md)
677. [AccessKeysSummary](modules/AccessKeysSummary.md)
678. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
679. [ConstraintsPanel](modules/ConstraintsPanel.md)
680. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
681. [WithheldValuesNote](modules/WithheldValuesNote.md)
682. [protectedQueryKeys](modules/protectedQueryKeys.md)
683. [settingsFieldLabels](modules/settingsFieldLabels.md)
684. [sharedUnlock](modules/sharedUnlock.md)
685. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
686. [AssigneeSelect](modules/AssigneeSelect.md)
687. [claimTime](modules/claimTime.md)
688. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
689. [SortableTaskItem](modules/SortableTaskItem.md)
690. [TaskCreateSections](modules/TaskCreateSections.md)
691. [TaskViewOptions](modules/TaskViewOptions.md)
692. [taskDraftStorage](modules/taskDraftStorage.md)
693. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
694. [taskRowValues](modules/taskRowValues.md)
695. [taskViewSession](modules/taskViewSession.md)
696. [useDraftDismissal](modules/useDraftDismissal.md)
697. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
698. [useTaskSelection](modules/useTaskSelection.md)
699. [ConnectionState](modules/ConnectionState.md)
700. [auditedChange](modules/auditedChange.md)
701. [roleAssignmentModes](modules/roleAssignmentModes.md)
702. [FilterBar](modules/FilterBar.md)
703. [InlineEmptyState](modules/InlineEmptyState.md)
704. [MasterProgress](modules/MasterProgress.md)
705. [MasterProgress.test](modules/MasterProgress.test.md)
706. [OverflowMenu](modules/OverflowMenu.md)
707. [PageLayout](modules/PageLayout.md)
708. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
709. [PageToolbar](modules/PageToolbar.md)
710. [PageToolbar.test](modules/PageToolbar.test.md)
711. [SectionCard](modules/SectionCard.md)
712. [SegmentedControl](modules/SegmentedControl.md)
713. [Select.test](modules/Select.test.md)
714. [StickyRail](modules/StickyRail.md)
715. [ViewSwitch](modules/ViewSwitch.md)
716. [index](modules/index.md)
717. [tone](modules/tone.md)
718. [projectStatusStyles](modules/projectStatusStyles.md)
719. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
720. [Pill](modules/Pill.md)
721. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
722. [tone.test](modules/tone.test.md)
723. [agentDispatch](modules/agentDispatch.md)
724. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
725. [connectAgent](modules/connectAgent.md)
726. [directoryModel](modules/directoryModel.md)
727. [connectAgent.test](modules/connectAgent.test.md)
728. [manifestLocations](modules/manifestLocations.md)
729. [manifestLocations.test](modules/manifestLocations.test.md)
730. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
731. [AgentTeamStepList](modules/AgentTeamStepList.md)
732. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
733. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
734. [statusScopes](modules/statusScopes.md)
735. [statusScopes.test](modules/statusScopes.test.md)
736. [firstRunSteps](modules/firstRunSteps.md)
737. [getStartedVisibility](modules/getStartedVisibility.md)
738. [sampleProject.fixture](modules/sampleProject.fixture.md)
739. [sampleProjectStore](modules/sampleProjectStore.md)
740. [setupReturn](modules/setupReturn.md)
741. [ElevationComplete](modules/ElevationComplete.md)
742. [accountMenuRow](modules/accountMenuRow.md)
743. [adminState](modules/adminState.md)
744. [credentialRemount](modules/credentialRemount.md)
745. [identityContext](modules/identityContext.md)
746. [adminUnlockPath](modules/adminUnlockPath.md)
747. [useProjectEditAccess](modules/useProjectEditAccess.md)
748. [mutationFeedback](modules/mutationFeedback.md)
749. [overviewTaskThread](modules/overviewTaskThread.md)
750. [planningMasters_masters](modules/planningMasters_masters.md)
751. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
752. [planningReturn](modules/planningReturn.md)
753. [planCheckpoints](modules/planCheckpoints.md)
754. [planCheckpoints.test](modules/planCheckpoints.test.md)
755. [planningTaskIssues](modules/planningTaskIssues.md)
756. [atRiskReasons](modules/atRiskReasons.md)
757. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
758. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
759. [scheduleEvidence](modules/scheduleEvidence.md)
760. [useIterationPanels](modules/useIterationPanels.md)
761. [scopeStore](modules/scopeStore.md)
762. [taskTransitions](modules/taskTransitions.md)
763. [taskTransitions.test](modules/taskTransitions.test.md)
764. [useLiveWindow](modules/useLiveWindow.md)
765. [workQueryFreshness](modules/workQueryFreshness.md)
766. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
767. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
768. [useAdminAccess](modules/useAdminAccess.md)
769. [useAdminView](modules/useAdminView.md)
770. [AdminUnlockButton](modules/AdminUnlockButton.md)
771. [AdminViewIndicator](modules/AdminViewIndicator.md)
772. [ReadOnlySessionFieldset](modules/ReadOnlySessionFieldset.md)
773. [Modal](modules/Modal.md)
774. [ConfirmDialog](modules/ConfirmDialog.md)
775. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
776. [useConfirmDialog](modules/useConfirmDialog.md)
777. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
778. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
779. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
780. [SlideOverDrawer](modules/SlideOverDrawer.md)
781. [useAdminView.test](modules/useAdminView.test.md)
782. [adminView](modules/adminView.md)
783. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
784. [emptyStates](modules/emptyStates.md)
785. [emptyStates.test](modules/emptyStates.test.md)
786. [firstRun](modules/firstRun.md)
787. [landing.en](modules/landing.en.md)
788. [landing.ru](modules/landing.ru.md)
789. [literals.ru](modules/literals.ru.md)
790. [pagination](modules/pagination.md)
791. [plan.ru](modules/plan.ru.md)
792. [planSchedule](modules/planSchedule.md)
793. [planWork](modules/planWork.md)
794. [planningInputMessages](modules/planningInputMessages.md)
795. [surfaces.ru](modules/surfaces.ru.md)
796. [teamwork.en](modules/teamwork.en.md)
797. [teamwork.ru](modules/teamwork.ru.md)
798. [timeEntries](modules/timeEntries.md)
799. [resources.en](modules/resources.en.md)
800. [agentDispatch.test](modules/agentDispatch.test.md)
801. [englishNames.test](modules/englishNames.test.md)
802. [i18n](modules/i18n.md)
803. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
804. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
805. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
806. [triageUtils](modules/triageUtils.md)
807. [StatusPill](modules/StatusPill.md)
808. [TriageToolbar](modules/TriageToolbar.md)
809. [dateLocale](modules/dateLocale.md)
810. [InteractiveCalendar](modules/InteractiveCalendar.md)
811. [formatsAndWording.test](modules/formatsAndWording.test.md)
812. [planWork.test](modules/planWork.test.md)
813. [resources.ru](modules/resources.ru.md)
814. [directoryModel.test](modules/directoryModel.test.md)
815. [i18n.test](modules/i18n.test.md)
816. [russianNames.test](modules/russianNames.test.md)
817. [schedulingDisplay](modules/schedulingDisplay.md)
818. [seedDisplay](modules/seedDisplay.md)
819. [SavedViewsControl](modules/SavedViewsControl.md)
820. [seedDisplay.test](modules/seedDisplay.test.md)
821. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
822. [destinations](modules/destinations.md)
823. [legacyPaths](modules/legacyPaths.md)
824. [LegacyRedirect](modules/LegacyRedirect.md)
825. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
826. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
827. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
828. [routeModules](modules/routeModules.md)
829. [DocumentMetadata](modules/DocumentMetadata.md)
830. [destinations.test](modules/destinations.test.md)
831. [helpContexts](modules/helpContexts.md)
832. [helpContexts.test](modules/helpContexts.test.md)
833. [scopeParams](modules/scopeParams.md)
834. [namedIteration](modules/namedIteration.md)
835. [namedIteration.test](modules/namedIteration.test.md)
836. [workScope](modules/workScope.md)
837. [useScopeLink](modules/useScopeLink.md)
838. [UndispatchableAgentRows](modules/UndispatchableAgentRows.md)
839. [Breadcrumbs](modules/Breadcrumbs.md)
840. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
841. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
842. [PlanReturnBar](modules/PlanReturnBar.md)
843. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
844. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
845. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
846. [SetupReturnBar](modules/SetupReturnBar.md)
847. [useScopeLink.test](modules/useScopeLink.test.md)
848. [workScope.test](modules/workScope.test.md)
849. [scopeParams.check.test](modules/scopeParams.check.test.md)
850. [workspaces](modules/workspaces.md)
851. [workspaces.test](modules/workspaces.test.md)
852. [LandingPage](modules/LandingPage.md)
853. [NotFoundPage](modules/NotFoundPage.md)
854. [healthService](modules/healthService.md)
855. [SystemHealthPanel](modules/SystemHealthPanel.md)
856. [stepUp](modules/stepUp.md)
857. [iterationStore](modules/iterationStore.md)
858. [iterationStore.test](modules/iterationStore.test.md)
859. [themeStore](modules/themeStore.md)
860. [BareLayout](modules/BareLayout.md)
861. [colorRoles.test](modules/colorRoles.test.md)
862. [planning-masters.test](modules/planning-masters.test.md)
863. [accessibilityInvariants](modules/accessibilityInvariants.md)
864. [modelAwareRouting](modules/modelAwareRouting.md)
865. [taskDetail](modules/taskDetail.md)
866. [identityFixtures](modules/identityFixtures.md)
867. [adminSession](modules/adminSession.md)
868. [lintRules.test](modules/lintRules.test.md)
869. [pageChrome](modules/pageChrome.md)
870. [renderWithProviders](modules/renderWithProviders.md)
871. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
872. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
873. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
874. [BareLayout.test](modules/BareLayout.test.md)
875. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
876. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
877. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
878. [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md)
879. [FilterBar.test](modules/FilterBar.test.md)
880. [OverflowMenu.test](modules/OverflowMenu.test.md)
881. [PageLayout.test](modules/PageLayout.test.md)
882. [ViewSwitch.test](modules/ViewSwitch.test.md)
883. [LandingPage.test](modules/LandingPage.test.md)
884. [renderWithProviders.test](modules/renderWithProviders.test.md)
885. [routeRegistry](modules/routeRegistry.md)
886. [setup](modules/setup.md)
887. [types_agent](modules/types_agent.md)
888. [analyticsScope](modules/analyticsScope.md)
889. [types_calendar](modules/types_calendar.md)
890. [deliveryMetrics](modules/deliveryMetrics.md)
891. [emailSettings](modules/emailSettings.md)
892. [executionUsage](modules/executionUsage.md)
893. [types_gantt](modules/types_gantt.md)
894. [types_github](modules/types_github.md)
895. [types_iteration](modules/types_iteration.md)
896. [types_label](modules/types_label.md)
897. [outboundWebhook](modules/outboundWebhook.md)
898. [types_project](modules/types_project.md)
899. [types_release](modules/types_release.md)
900. [requestSource](modules/requestSource.md)
901. [savedView](modules/savedView.md)
902. [schedulingRules](modules/schedulingRules.md)
903. [EffortModifierCard](modules/EffortModifierCard.md)
904. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
905. [SchedulingPassCard](modules/SchedulingPassCard.md)
906. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
907. [systemSettings](modules/systemSettings.md)
908. [types_task](modules/types_task.md)
909. [types_team](modules/types_team.md)
910. [types_template](modules/types_template.md)
911. [types_triage](modules/types_triage.md)
912. [workMetrics](modules/workMetrics.md)
913. [agentAccess](modules/agentAccess.md)
914. [useAgentAccess](modules/useAgentAccess.md)
915. [copyText](modules/copyText.md)
916. [CopyableBlock](modules/CopyableBlock.md)
917. [copyText.test](modules/copyText.test.md)
918. [focusLifecycle](modules/focusLifecycle.md)
919. [focusLifecycle.test](modules/focusLifecycle.test.md)
920. [formatDate](modules/formatDate.md)
921. [AgentAdminSessionBanner](modules/AgentAdminSessionBanner.md)
922. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
923. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
924. [ModelCatalog](modules/ModelCatalog.md)
925. [ModelBindings](modules/ModelBindings.md)
926. [RuntimeIdentity](modules/RuntimeIdentity.md)
927. [TriageRow](modules/TriageRow.md)
928. [planEvidence](modules/planEvidence.md)
929. [graphLimitError](modules/graphLimitError.md)
930. [modelRouting](modules/modelRouting.md)
931. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
932. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
933. [modelRouting.test](modules/modelRouting.test.md)
934. [safeUrl](modules/safeUrl.md)
935. [sessionMode](modules/sessionMode.md)
936. [apiError](modules/apiError.md)
937. [QueryState](modules/QueryState.md)
938. [taskEditorContract](modules/taskEditorContract.md)
939. [TaskBriefEditor](modules/TaskBriefEditor.md)
940. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
941. [TriageDraftPreview](modules/TriageDraftPreview.md)
942. [TriageSuggestions](modules/TriageSuggestions.md)
943. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
944. [mutationFeedback.test](modules/mutationFeedback.test.md)
945. [adminAccess](modules/adminAccess.md)
946. [api](modules/api.md)
947. [identityService](modules/identityService.md)
948. [AdminKeyUsagePanel](modules/AdminKeyUsagePanel.md)
949. [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md)
950. [AdminMembersPanel](modules/AdminMembersPanel.md)
951. [AdminMembersPanel.test](modules/AdminMembersPanel.test.md)
952. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
953. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
954. [LocalAdminCodeForm](modules/LocalAdminCodeForm.md)
955. [AdminAccessPanel](modules/AdminAccessPanel.md)
956. [useAdminUnlock](modules/useAdminUnlock.md)
957. [AdminLockedSurface](modules/AdminLockedSurface.md)
958. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
959. [AdminAccessGate](modules/AdminAccessGate.md)
960. [AgentAdminSession.test](modules/AgentAdminSession.test.md)
961. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
962. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
963. [StepUpPrompt](modules/StepUpPrompt.md)
964. [StepUpPrompt.test](modules/StepUpPrompt.test.md)
965. [NativeConnectionPage](modules/NativeConnectionPage.md)
966. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
967. [agentService](modules/agentService.md)
968. [ConnectionSteps](modules/ConnectionSteps.md)
969. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
970. [IdentityChangeRemedy](modules/IdentityChangeRemedy.md)
971. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
972. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
973. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
974. [useWaitingAgents](modules/useWaitingAgents.md)
975. [agentService.refusal.test](modules/agentService.refusal.test.md)
976. [agentService.test](modules/agentService.test.md)
977. [api.stepUp.test](modules/api.stepUp.test.md)
978. [deliveryMetricsService](modules/deliveryMetricsService.md)
979. [discussionService](modules/discussionService.md)
980. [TaskDiscussion](modules/TaskDiscussion.md)
981. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
982. [emailSettingsService](modules/emailSettingsService.md)
983. [executionUsageService](modules/executionUsageService.md)
984. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
985. [ganttService](modules/ganttService.md)
986. [githubService](modules/githubService.md)
987. [labelService](modules/labelService.md)
988. [LabelSelector](modules/LabelSelector.md)
989. [outboundWebhookService](modules/outboundWebhookService.md)
990. [planShareService](modules/planShareService.md)
991. [PlanShareSection](modules/PlanShareSection.md)
992. [PlanShareSection.test](modules/PlanShareSection.test.md)
993. [PlanSharePage](modules/PlanSharePage.md)
994. [PlanSharePage.test](modules/PlanSharePage.test.md)
995. [planningInputService](modules/planningInputService.md)
996. [usePlanningObservation](modules/usePlanningObservation.md)
997. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
998. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
999. [calendarService](modules/calendarService.md)
1000. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
1001. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
1002. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
1003. [PersonCapacity](modules/PersonCapacity.md)
1004. [PersonCapacity.test](modules/PersonCapacity.test.md)
1005. [exportService](modules/exportService.md)
1006. [IterationImportDialog](modules/IterationImportDialog.md)
1007. [iterationService](modules/iterationService.md)
1008. [CapacityIssueList](modules/CapacityIssueList.md)
1009. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1010. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
1011. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1012. [planProgress.test](modules/planProgress.test.md)
1013. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
1014. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
1015. [useWorkScope](modules/useWorkScope.md)
1016. [useAnalyticsScope](modules/useAnalyticsScope.md)
1017. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1018. [useWorkScope.test](modules/useWorkScope.test.md)
1019. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
1020. [IdentityProvider](modules/IdentityProvider.md)
1021. [useLiveWindow.test](modules/useLiveWindow.test.md)
1022. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
1023. [planningInputService.test](modules/planningInputService.test.md)
1024. [projectService](modules/projectService.md)
1025. [IterationForm](modules/IterationForm.md)
1026. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1027. [IterationForm.test](modules/IterationForm.test.md)
1028. [ScopeBar](modules/ScopeBar.md)
1029. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1030. [ScopeBar.test](modules/ScopeBar.test.md)
1031. [AddMilestoneModal](modules/AddMilestoneModal.md)
1032. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1033. [SetDatesPopover](modules/SetDatesPopover.md)
1034. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
1035. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
1036. [CreateProjectModal](modules/CreateProjectModal.md)
1037. [FirstRunLanding](modules/FirstRunLanding.md)
1038. [useFirstRunProgress](modules/useFirstRunProgress.md)
1039. [useGetStarted](modules/useGetStarted.md)
1040. [useNextSetupAction](modules/useNextSetupAction.md)
1041. [NextStepEmptyState](modules/NextStepEmptyState.md)
1042. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
1043. [releaseService](modules/releaseService.md)
1044. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
1045. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
1046. [requestSourceService](modules/requestSourceService.md)
1047. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1048. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1049. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1050. [savedViewService](modules/savedViewService.md)
1051. [schedulingRulesService](modules/schedulingRulesService.md)
1052. [sessionService](modules/sessionService.md)
1053. [snapshotService](modules/snapshotService.md)
1054. [snapshotVersions.test](modules/snapshotVersions.test.md)
1055. [systemSettingsService](modules/systemSettingsService.md)
1056. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
1057. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
1058. [taskService](modules/taskService.md)
1059. [NotificationsPanel](modules/NotificationsPanel.md)
1060. [DeliveryDependencies](modules/DeliveryDependencies.md)
1061. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
1062. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1063. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1064. [ImportTasksModal](modules/ImportTasksModal.md)
1065. [MetricCount](modules/MetricCount.md)
1066. [QuickCapture](modules/QuickCapture.md)
1067. [QuickCapture.test](modules/QuickCapture.test.md)
1068. [TaskContextSummary](modules/TaskContextSummary.md)
1069. [TaskDependencySelector](modules/TaskDependencySelector.md)
1070. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1071. [TaskMergeDialog](modules/TaskMergeDialog.md)
1072. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
1073. [TaskPostponeForm](modules/TaskPostponeForm.md)
1074. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1075. [TaskRecordAcceptance](modules/TaskRecordAcceptance.md)
1076. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
1077. [TaskReviewHistory](modules/TaskReviewHistory.md)
1078. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1079. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1080. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
1081. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
1082. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1083. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1084. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
1085. [useAgentRowFacts](modules/useAgentRowFacts.md)
1086. [useTaskReviewer](modules/useTaskReviewer.md)
1087. [TaskReviewer](modules/TaskReviewer.md)
1088. [TriageActionModal](modules/TriageActionModal.md)
1089. [TriageList](modules/TriageList.md)
1090. [TriageList.test](modules/TriageList.test.md)
1091. [overviewBacklog](modules/overviewBacklog.md)
1092. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
1093. [teamService](modules/teamService.md)
1094. [TeamForm](modules/TeamForm.md)
1095. [TeamForm.test](modules/TeamForm.test.md)
1096. [capacityMutations](modules/capacityMutations.md)
1097. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
1098. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
1099. [VacationManager](modules/VacationManager.md)
1100. [GanttBarInputs](modules/GanttBarInputs.md)
1101. [AssigneePicker](modules/AssigneePicker.md)
1102. [useTaskRowEdits](modules/useTaskRowEdits.md)
1103. [useIterationRowData](modules/useIterationRowData.md)
1104. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
1105. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
1106. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1107. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1108. [ImportTeamModal](modules/ImportTeamModal.md)
1109. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
1110. [TeamProfileManager](modules/TeamProfileManager.md)
1111. [TeamDirectory](modules/TeamDirectory.md)
1112. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1113. [VacationCsvImport](modules/VacationCsvImport.md)
1114. [sampleProject](modules/sampleProject.md)
1115. [SampleProjectAction](modules/SampleProjectAction.md)
1116. [LocalProfilePicker](modules/LocalProfilePicker.md)
1117. [GetStartedPanel](modules/GetStartedPanel.md)
1118. [AccountMenu](modules/AccountMenu.md)
1119. [UserSessionBadge](modules/UserSessionBadge.md)
1120. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
1121. [IdentityProvider.test](modules/IdentityProvider.test.md)
1122. [assignmentOptions](modules/assignmentOptions.md)
1123. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
1124. [PlanReviewSection](modules/PlanReviewSection.md)
1125. [templateService](modules/templateService.md)
1126. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
1127. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
1128. [timeEntryService](modules/timeEntryService.md)
1129. [useTimeEntries](modules/useTimeEntries.md)
1130. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1131. [TimeEntriesReport](modules/TimeEntriesReport.md)
1132. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1133. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1134. [timeEntryService.test](modules/timeEntryService.test.md)
1135. [triageService](modules/triageService.md)
1136. [AppSidebar](modules/AppSidebar.md)
1137. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1138. [AppSidebar.test](modules/AppSidebar.test.md)
1139. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1140. [TriageDetailPanel](modules/TriageDetailPanel.md)
1141. [TriageConvertSource](modules/TriageConvertSource.md)
1142. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1143. [usePlanningReadiness](modules/usePlanningReadiness.md)
1144. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1145. [planningScope.test](modules/planningScope.test.md)
1146. [workspaceApi](modules/workspaceApi.md)
1147. [pageChrome.test](modules/pageChrome.test.md)
1148. [scopedPageRender.test](modules/scopedPageRender.test.md)
1149. [apiError.routing.test](modules/apiError.routing.test.md)
1150. [protectedQueries](modules/protectedQueries.md)
1151. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1152. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1153. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1154. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1155. [AgentAccessPanel](modules/AgentAccessPanel.md)
1156. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1157. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1158. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1159. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1160. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1161. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1162. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1163. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1164. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1165. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1166. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1167. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1168. [usePipeline](modules/usePipeline.md)
1169. [AgentModelAdministration](modules/AgentModelAdministration.md)
1170. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1171. [TeamPage](modules/TeamPage.md)
1172. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1173. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1174. [TeamPage.test](modules/TeamPage.test.md)
1175. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1176. [routingCheck](modules/routingCheck.md)
1177. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1178. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1179. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1180. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1181. [TaskReassign](modules/TaskReassign.md)
1182. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1183. [TaskSelectionBar](modules/TaskSelectionBar.md)
1184. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1185. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1186. [ContextHelp](modules/ContextHelp.md)
1187. [AppTopNav](modules/AppTopNav.md)
1188. [AppTopNav.test](modules/AppTopNav.test.md)
1189. [ContextHelp.test](modules/ContextHelp.test.md)
1190. [shellViewport.test](modules/shellViewport.test.md)
1191. [AccountMenu.test](modules/AccountMenu.test.md)
1192. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1193. [SettingsPage](modules/SettingsPage.md)
1194. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1195. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1196. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1197. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1198. [taskFilterDefaults](modules/taskFilterDefaults.md)
1199. [TaskFiltersBar](modules/TaskFiltersBar.md)
1200. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1201. [taskViewParams](modules/taskViewParams.md)
1202. [taskViewParams.test](modules/taskViewParams.test.md)
1203. [taskViewState](modules/taskViewState.md)
1204. [savedViewState](modules/savedViewState.md)
1205. [useSavedViewManager](modules/useSavedViewManager.md)
1206. [savedViewState.test](modules/savedViewState.test.md)
1207. [taskFilters](modules/taskFilters.md)
1208. [taskFilters.test](modules/taskFilters.test.md)
1209. [taskState](modules/taskState.md)
1210. [ReleaseForm](modules/ReleaseForm.md)
1211. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1212. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1213. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1214. [StatusChangeControl](modules/StatusChangeControl.md)
1215. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1216. [TaskWorkPanel](modules/TaskWorkPanel.md)
1217. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1218. [TaskPostponement.test](modules/TaskPostponement.test.md)
1219. [TaskReadView](modules/TaskReadView.md)
1220. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1221. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1222. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1223. [TaskReadView.test](modules/TaskReadView.test.md)
1224. [TaskReassign.test](modules/TaskReassign.test.md)
1225. [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md)
1226. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1227. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1228. [taskSearchResults](modules/taskSearchResults.md)
1229. [CommandMenu](modules/CommandMenu.md)
1230. [AppShell](modules/AppShell.md)
1231. [App](modules/App.md)
1232. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1233. [AppShell.test](modules/AppShell.test.md)
1234. [CommandMenu.test](modules/CommandMenu.test.md)
1235. [taskStateChip](modules/taskStateChip.md)
1236. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1237. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1238. [taskRowParts](modules/taskRowParts.md)
1239. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1240. [KanbanCard](modules/KanbanCard.md)
1241. [KanbanColumn](modules/KanbanColumn.md)
1242. [KanbanColumn.test](modules/KanbanColumn.test.md)
1243. [TaskRow](modules/TaskRow.md)
1244. [StoppedWork.test](modules/StoppedWork.test.md)
1245. [TaskRow.test](modules/TaskRow.test.md)
1246. [src_main](modules/src_main.md)
1247. [SettingsPage.test](modules/SettingsPage.test.md)
1248. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1249. [teamMemberLabels](modules/teamMemberLabels.md)
1250. [InitiativeForm](modules/InitiativeForm.md)
1251. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1252. [RoadmapView](modules/RoadmapView.md)
1253. [RoadmapView.test](modules/RoadmapView.test.md)
1254. [sampleProject.test](modules/sampleProject.test.md)
1255. [templateDefaults](modules/templateDefaults.md)
1256. [ProjectForm](modules/ProjectForm.md)
1257. [ProjectForm.test](modules/ProjectForm.test.md)
1258. [TaskForm](modules/TaskForm.md)
1259. [AssigneePicker.test](modules/AssigneePicker.test.md)
1260. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1261. [BacklogPanel](modules/BacklogPanel.md)
1262. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1263. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1264. [TaskEditDrawer](modules/TaskEditDrawer.md)
1265. [GanttChart](modules/GanttChart.md)
1266. [GanttChart.test](modules/GanttChart.test.md)
1267. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1268. [ProjectTaskTree](modules/ProjectTaskTree.md)
1269. [ProjectTasksTab](modules/ProjectTasksTab.md)
1270. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1271. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1272. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1273. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1274. [TaskForm.test](modules/TaskForm.test.md)
1275. [TaskFormSections.test](modules/TaskFormSections.test.md)
1276. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1277. [GanttPage](modules/GanttPage.md)
1278. [GanttPage.test](modules/GanttPage.test.md)
1279. [MyWorkPage](modules/MyWorkPage.md)
1280. [MyWorkPage.test](modules/MyWorkPage.test.md)
1281. [TriagePage](modules/TriagePage.md)
1282. [TriagePage.test](modules/TriagePage.test.md)
1283. [ganttChrome.test](modules/ganttChrome.test.md)
1284. [visibleWork](modules/visibleWork.md)
1285. [KanbanBoard](modules/KanbanBoard.md)
1286. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1287. [KanbanBoard.test](modules/KanbanBoard.test.md)
1288. [TaskList](modules/TaskList.md)
1289. [TaskList.test](modules/TaskList.test.md)
1290. [overviewSignals](modules/overviewSignals.md)
1291. [PipelineView](modules/PipelineView.md)
1292. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1293. [overviewSignals.test](modules/overviewSignals.test.md)
1294. [TasksPage](modules/TasksPage.md)
1295. [backlogScope.test](modules/backlogScope.test.md)
1296. [TasksPage.board.test](modules/TasksPage.board.test.md)
1297. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1298. [TasksPage.test](modules/TasksPage.test.md)
1299. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1300. [visibleWork.test](modules/visibleWork.test.md)
1301. [workNumbers](modules/workNumbers.md)
1302. [OnTrackSummary](modules/OnTrackSummary.md)
1303. [StatusDistribution](modules/StatusDistribution.md)
1304. [IterationOutlook.test](modules/IterationOutlook.test.md)
1305. [CapacityTable](modules/CapacityTable.md)
1306. [TeamList](modules/TeamList.md)
1307. [CapacitySection](modules/CapacitySection.md)
1308. [CapacitySection.test](modules/CapacitySection.test.md)
1309. [IterationCapacityLine](modules/IterationCapacityLine.md)
1310. [TeamList.test](modules/TeamList.test.md)
1311. [IterationList](modules/IterationList.md)
1312. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1313. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1314. [PlanBlockersSection](modules/PlanBlockersSection.md)
1315. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1316. [PlanScheduleSection](modules/PlanScheduleSection.md)
1317. [PlanWorkSection](modules/PlanWorkSection.md)
1318. [projectDetailShared](modules/projectDetailShared.md)
1319. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1320. [MilestonesSection](modules/MilestonesSection.md)
1321. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1322. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1323. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1324. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1325. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1326. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1327. [WorkMetricsLine](modules/WorkMetricsLine.md)
1328. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1329. [MetricCount.test](modules/MetricCount.test.md)
1330. [planningLinks.test](modules/planningLinks.test.md)
1331. [AnalyticsPage](modules/AnalyticsPage.md)
1332. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1333. [scopedPages.test](modules/scopedPages.test.md)
1334. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1335. [OverviewPage](modules/OverviewPage.md)
1336. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1337. [OverviewPage.test](modules/OverviewPage.test.md)
1338. [PlanPage](modules/PlanPage.md)
1339. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1340. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1341. [PlanIterations.test](modules/PlanIterations.test.md)
1342. [PlanPage.test](modules/PlanPage.test.md)
1343. [ProjectDetailPage](modules/ProjectDetailPage.md)
1344. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1345. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1346. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1347. [ProjectsPage](modules/ProjectsPage.md)
1348. [ProjectsPage.test](modules/ProjectsPage.test.md)
1349. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1350. [vite.config](modules/vite.config.md)
1351. [vitest.config](modules/vitest.config.md)
1352. [create_agent_actor](modules/create_agent_actor.md)
1353. [generate_workchord_keys](modules/generate_workchord_keys.md)
1354. [setup_agent_team](modules/setup_agent_team.md)
1355. [build_agent_skills](modules/build_agent_skills.md)
1356. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1357. [android_qualification](modules/android_qualification.md)
1358. [android_web_peer](modules/android_web_peer.md)
1359. [apt_runtime](modules/apt_runtime.md)
1360. [browser_performance](modules/browser_performance.md)
1361. [browser_planning_inputs](modules/browser_planning_inputs.md)
1362. [browser_worker](modules/browser_worker.md)
1363. [browser_managed_work](modules/browser_managed_work.md)
1364. [browser_write_readback](modules/browser_write_readback.md)
1365. [check_markdown_links](modules/check_markdown_links.md)
1366. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1367. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1368. [ci_runtime](modules/ci_runtime.md)
1369. [classify_change_scope](modules/classify_change_scope.md)
1370. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1371. [postgres_runtime](modules/postgres_runtime.md)
1372. [qualify_iteration_job](modules/qualify_iteration_job.md)
1373. [run_android_checks](modules/run_android_checks.md)
1374. [run_disposable_checks](modules/run_disposable_checks.md)
1375. [select_backend_tests](modules/select_backend_tests.md)
1376. [serve_disposable_api](modules/serve_disposable_api.md)
1377. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1378. [test_apt_runtime](modules/test_apt_runtime.md)
1379. [test_check_markdown_links](modules/test_check_markdown_links.md)
1380. [test_ci_runtime](modules/test_ci_runtime.md)
1381. [test_classify_change_scope](modules/test_classify_change_scope.md)
1382. [test_database_shards](modules/test_database_shards.md)
1383. [test_native_runtimes](modules/test_native_runtimes.md)
1384. [test_select_backend_tests](modules/test_select_backend_tests.md)
1385. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1386. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1387. [start_demo_workspace](modules/start_demo_workspace.md)
1388. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1389. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1390. [generate_client_contract](modules/generate_client_contract.md)
1391. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1392. [load_common](modules/load_common.md)
1393. [collect](modules/collect.md)
1394. [result](modules/result.md)
1395. [compare](modules/compare.md)
1396. [finalize](modules/finalize.md)
1397. [qualify](modules/qualify.md)
1398. [resilience](modules/resilience.md)
1399. [run](modules/run.md)
1400. [seal](modules/seal.md)
1401. [seed](modules/seed.md)
1402. [source_binding](modules/source_binding.md)
1403. [local_baseline](modules/local_baseline.md)
1404. [service_worksets](modules/service_worksets.md)
1405. [explorer_cards](modules/explorer_cards.md)
1406. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1407. [isolated_rehearsal](modules/isolated_rehearsal.md)
1408. [record_release_deployment](modules/record_release_deployment.md)
1409. [seed_adoption_env](modules/seed_adoption_env.md)
1410. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [admin_read](modules/admin_read.md) | `ADMIN_READ_ROUTES = frozenset`, `_SECRET_NAME_PARTS = frozenset` |
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [iteration_release](modules/iteration_release.md) | `SHA = re.compile`, `ENVIRONMENT_NAME = re.compile`, `DEPLOYMENT_ENVIRONMENT = re.compile`, `REMOTE_NAME = re.compile` |
| [iteration_review](modules/iteration_review.md) | `SERVER_APPROVAL_FEATURES = frozenset` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [http_authority](modules/http_authority.md) | `_STEP_UP_PATTERNS = tuple` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
| [app_maintenance](modules/app_maintenance.md) | `SAFE_HTTP_METHODS = frozenset`, `_CORRELATION_ID_PATTERN = re.compile` |
| [mcp_agent_tools](modules/mcp_agent_tools.md) | `_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter`, `_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter`, `_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter` |
| [mcp_server](modules/mcp_server.md) | `_http_agent_key = ContextVar`, `READ_ONLY_TOOL = ToolAnnotations`, `WRITE_TOOL = ToolAnnotations`, `REMOVAL_TOOL = ToolAnnotations`, `mcp = create_mcp_server` |
| [migrations_env](modules/migrations_env.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `config.set_main_option`, `fileConfig`, `run_migrations_offline`, `run_migrations_online` |
| [models_agent](modules/models_agent.md) | `TeamMemberProfile.agent_connected = column_property` |
| [models_calendar](modules/models_calendar.md) | `iteration_annual_calendars = Table`, `profile_annual_calendars = Table` |
| [delivery_observation](modules/delivery_observation.md) | `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen`, `event.listen` |
| [models_execution_usage](modules/models_execution_usage.md) | `event.listen`, `event.listen` |
| [recovery](modules/recovery.md) | `event.listen` |
| [models_release](modules/models_release.md) | `release_tasks = Table` |
| [models_runtime_observation](modules/models_runtime_observation.md) | `event.listen` |
| [models_task_replacement](modules/models_task_replacement.md) | `Task.successor_task_id = column_property`, `Task.successor_kind = column_property` |
| [team_member](modules/team_member.md) | `TeamMember.assignee_kind = column_property` |
| [observability](modules/observability.md) | `logger = logging.getLogger` |
| [refusal_next_steps](modules/refusal_next_steps.md) | `_RECORD_PROVENANCE = _step`, `_ASSIGN_INDEPENDENT_VERIFIER = _step`, `_READY_TEAM_ACTOR = _step`, `NOT_REFUSAL_CODES = frozenset` |
| [routers_agent](modules/routers_agent.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [agent_catalog](modules/agent_catalog.md) | `router = APIRouter` |
| [routers_agent_connect](modules/routers_agent_connect.md) | `router = APIRouter` |
| [routers_agent_planning](modules/routers_agent_planning.md) | `router = APIRouter` |
| [agent_skill_bundles](modules/agent_skill_bundles.md) | `router = APIRouter`, `well_known_router = APIRouter` |
| [calendars](modules/calendars.md) | `router = APIRouter` |
| [routers_capacity](modules/routers_capacity.md) | `router = APIRouter` |
| [delivery_dependencies](modules/delivery_dependencies.md) | `router = APIRouter` |
| [routers_discussion](modules/routers_discussion.md) | `router = APIRouter` |
| [routers_email_settings](modules/routers_email_settings.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [export](modules/export.md) | `router = APIRouter` |
| [routers_gantt](modules/routers_gantt.md) | `router = APIRouter` |
| [routers_github](modules/routers_github.md) | `router = APIRouter` |
| [routers_identity](modules/routers_identity.md) | `router = APIRouter`, `WORKSPACE_ADMIN_ROLES = frozenset` |
| [routers_intake](modules/routers_intake.md) | `router = APIRouter` |
| [iterations](modules/iterations.md) | `router = APIRouter` |
| [labels](modules/labels.md) | `router = APIRouter` |
| [routers_llm](modules/routers_llm.md) | `router = APIRouter` |
| [maintenance_windows](modules/maintenance_windows.md) | `router = APIRouter` |
| [outbound_webhooks](modules/outbound_webhooks.md) | `router = APIRouter` |
| [plan_shares](modules/plan_shares.md) | `router = APIRouter` |
| [projects](modules/projects.md) | `router = APIRouter` |
| [request_sources](modules/request_sources.md) | `router = APIRouter` |
| [saved_views](modules/saved_views.md) | `router = APIRouter` |
| [routers_scheduling_rules](modules/routers_scheduling_rules.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_session](modules/routers_session.md) | `router = APIRouter` |
| [snapshots](modules/snapshots.md) | `router = APIRouter` |
| [routers_system_settings](modules/routers_system_settings.md) | `router = APIRouter` |
| [routers_task_domain](modules/routers_task_domain.md) | `router = APIRouter` |
| [tasks](modules/tasks.md) | `router = APIRouter`, `logger = logging.getLogger` |
| [routers_team](modules/routers_team.md) | `router = APIRouter` |
| [templates](modules/templates.md) | `router = APIRouter` |
| [time_entries](modules/time_entries.md) | `router = APIRouter` |
| [routers_triage](modules/routers_triage.md) | `router = APIRouter` |
| [runtime_telemetry](modules/runtime_telemetry.md) | `metrics = MetricRegistry`, `activity = RuntimeActivity`, `correlation_id_context = ContextVar` |
| [schemas_agent](modules/schemas_agent.md) | `SUPPORTED_AGENT_SCOPES = frozenset`, `HARNESS_KIND_PATTERN = re.compile` |
| [agent_routing](modules/agent_routing.md) | `MAX_REASON_CODES = len` |
| [agent_team_setup](modules/agent_team_setup.md) | `_BINDING_KEY_RE = re.compile`, `AGENT_TEAM_ROLE_RULE_FIELDS = frozenset`, `SECRET_QUERY_KEYS = frozenset` |
| [schemas_gantt](modules/schemas_gantt.md) | `GanttTask.model_rebuild` |
| [schemas_model_card](modules/schemas_model_card.md) | `_NOT_NULL_ON_UPDATE = frozenset` |
| [schemas_network_access](modules/schemas_network_access.md) | `FINGERPRINT_PATTERN = re.compile` |
| [schemas_release](modules/schemas_release.md) | `DEPLOYMENT_CLOCK_SKEW = timedelta` |
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [admin_elevation](modules/admin_elevation.md) | `FAILURE_WINDOW = timedelta`, `LOCAL_CODE_LIFETIME = timedelta`, `WORKSPACE_ADMIN_ROLES = frozenset` |
| [admin_key_usage](modules/admin_key_usage.md) | `ADMIN_KEY_USE_WRITE_INTERVAL = timedelta` |
| [agent_dispatchability](modules/agent_dispatchability.md) | `ANY_TEAM = DispatchTeam` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DEFINITION_CRITERION_KEYS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType`, `ROLE_PROFILE_ASSIGNMENT_MODES = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [identity_service](modules/identity_service.md) | `LOGIN_ATTEMPT_LIFETIME = timedelta` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [services_network_access](modules/services_network_access.md) | `_SHARED_ADDRESS_SPACE = ipaddress.ip_network`, `_UNIQUE_LOCAL = ipaddress.ip_network` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [project_github_repository_service](modules/project_github_repository_service.md) | `_REPOSITORY = re.compile` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [system_settings_service](modules/system_settings_service.md) | `logger = logging.getLogger`, `LEGACY_EMAIL_SETTINGS_FILE = Path` |
| [task_display_state](modules/task_display_state.md) | `STORED_STATES = tuple` |
| [task_reactivation_service](modules/task_reactivation_service.md) | `logger = logging.getLogger` |
| [task_replacement_service](modules/task_replacement_service.md) | `logger = logging.getLogger` |
| [task_routing_service](modules/task_routing_service.md) | `_TEXT_ROUTING = re.compile`, `_FIRST_SENTENCE = re.compile`, `_INLINE = re.compile`, `_MOVES = re.compile`, `_REVIEWER = re.compile`, `_INDEPENDENT = re.compile` |
| [web_intake_service](modules/web_intake_service.md) | `default_web_intake_rate_limiter = WebIntakeRateLimiter` |
| [settings_read](modules/settings_read.md) | `READABLE_SETTINGS_PATHS = frozenset` |
| [github_links](modules/github_links.md) | `_FULL_COMMIT_SHA = re.compile` |
| [text_similarity](modules/text_similarity.md) | `TOKEN_PATTERN = re.compile` |
| [test_autonomy_foundation](modules/test_autonomy_foundation.md) | `NOW = datetime` |
| [test_server_acceptance](modules/test_server_acceptance.md) | `NOW = datetime.now(UTC).replace`, `PRIVATE_KEY = Ed25519PrivateKey.from_private_bytes`, `PUBLIC_KEY_BYTES = PRIVATE_KEY.public_key().public_bytes`, `PUBLIC_KEY_BASE64 = base64.b64encode(PUBLIC_KEY_BYTES).decode` |
| [test_work_package_service](modules/test_work_package_service.md) | `DIGESTS = tuple` |
| [conftest](modules/conftest.md) | `os.environ.setdefault` |
| [postgresql_migrations_env](modules/postgresql_migrations_env.md) | `run_migrations_offline`, `run_migrations_online` |
| [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md) | `MIGRATION = importlib.import_module` |
| [test_admin_step_up_migration](modules/test_admin_step_up_migration.md) | `MIGRATION = importlib.import_module` |
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_model_cards_migration](modules/test_model_cards_migration.md) | `_CARD = text` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md) | `MIGRATION = importlib.import_module` |
| [test_release_move_archive_migration](modules/test_release_move_archive_migration.md) | `MIGRATION = importlib.import_module` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_run_harness_session_migration](modules/test_run_harness_session_migration.md) | `MIGRATION = importlib.import_module` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [legacy_iteration](modules/legacy_iteration.md) | `legacy_iterations = Table` |
| [test_admin_step_up](modules/test_admin_step_up.md) | `NON_ASCII = 'csrf-é'.encode` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_dispatchability](modules/test_agent_dispatchability.md) | `WORKER_SCOPES = json.dumps`, `PM_SCOPES = json.dumps` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `both_databases = pytest.mark.parametrize` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md) | `ROLE_GUIDES = sorted` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures`, `both_databases = pytest.mark.parametrize` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_demo_workspace](modules/test_demo_workspace.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_github_release_publication](modules/test_github_release_publication.md) | `PUBLISHED_AT = datetime` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_lan_gateway_configuration](modules/test_lan_gateway_configuration.md) | `TEMPLATE_VARIABLE = re.compile` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | `CODE_SHAPE = re.compile` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | `example = _load_example`, `SUPPORTED = list`, `OLDER = sorted` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_team_pm_recovery](modules/test_team_pm_recovery.md) | `DATABASES = pytest.mark.parametrize` |
| [test_team_topology_read](modules/test_team_topology_read.md) | `pytestmark = pytest.mark.usefixtures` |
| [single-page-toolbar](modules/single-page-toolbar.md) | `CALL = Symbol`, `DYNAMIC = Symbol`, `ALL = Symbol`, `WRAPPERS = Set`, `ELEMENT_FACTORIES = Set`, `MUTATING_METHODS = Set`, `PER_ITEM_METHODS = Set`, `exportCache = Map` |
| [check-bundle-budget](modules/check-bundle-budget.md) | `BUDGETS = freeze` |
| [check-query-feedback](modules/check-query-feedback.md) | `HOOK_KINDS = Map` |
| [check-tailwind-classes](modules/check-tailwind-classes.md) | `semanticRoots = Set`, `colorUtilityPrefixes = sort`, `colorUtilitySource = join`, `semanticRootSource = join`, `semanticClassPattern = RegExp`, `legacyClassPattern = RegExp`, `rawPaletteClassPattern = RegExp`, `darkVariantClassPattern = RegExp`, `arbitraryColorClassPattern = RegExp`, `translucentSemanticTextPattern = RegExp`, `globalsCss = readFileSync`, `semanticColorNames = Set` |
| [check-task-selection-layout](modules/check-task-selection-layout.md) | `appUrl = arg`, `pagePath = arg`, `devtoolsUrl = arg`, `shotsDir = arg`, `maxFirstRow = Number`, `log` |
| [find-unread-i18n-keys](modules/find-unread-i18n-keys.md) | `srcRoot = resolve`, `resourceFiles = Set`, `sourceFiles = filesUnder`, `parsed = Map`, `importMaps = Map`, `english = get`, `englishObject = resolveObject`, `translationProperty = find`, `fullKeys = Set`, `keyLocations = Map`, `subtreeKeys = Map`, `flattenResolved`, `usedLiterals = Set`, `dynamicPrefixes = Set`, `dynamicLookups = Map`, `usedSubtrees = Set`, `relevantDynamicPrefixes = sort`, `unmatched = filter`, `sort`, `retiredUnread = filter`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log`, `log` |
| [find-unused-exports](modules/find-unused-exports.md) | `srcRoot = resolve`, `scopes = flatMap`, `sourceFiles = filesUnder`, `parsed = Map`, `exports = Map`, `imported = Map`, `selected = sort`, `log`, `log`, `log` |
| [App.legacyRoutes.test](modules/App.legacyRoutes.test.md) | `mock`, `mock`, `describe` |
| [App](modules/App.md) | `OverviewPage = lazy`, `LandingPage = lazy`, `PlanPage = lazy`, `PlanSharePage = lazy`, `TeamPage = lazy`, `TasksPage = lazy`, `MyWorkPage = lazy`, `NativeConnectionPage = lazy`, `TriagePage = lazy`, `ProjectsPage = lazy`, `ProjectDetailPage = lazy`, `ProjectReleaseDetailPage = lazy`, `GanttPage = lazy`, `AnalyticsPage = lazy`, `SettingsPage = lazy`, `NotFoundPage = lazy` |
| [UserSessionBadge.test](modules/UserSessionBadge.test.md) | `sessionServiceMock = hoisted`, `mock`, `describe` |
| [AdminLockedSurface.test](modules/AdminLockedSurface.test.md) | `mock`, `describe` |
| [AdminViewIndicator.test](modules/AdminViewIndicator.test.md) | `describe` |
| [AgentAdminSession.test](modules/AgentAdminSession.test.md) | `mock`, `describe` |
| [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md) | `sources = glob`, `describe` |
| [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [AssignedAgentsSummary](modules/AssignedAgentsSummary.md) | `KNOWN_PURPOSES = Set`, `KNOWN_STATES = Set` |
| [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md) | `describe` |
| [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md) | `agentServiceMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `mock`, `dispatchableRoster = map`, `describe`, `describe` |
| [TaskRoutingPanel](modules/TaskRoutingPanel.md) | `SKILL_CATALOG_READ_SCOPES = Set`, `TEAM_ASSIGNMENT_READ_SCOPES = Set` |
| [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md) | `metrics = hoisted`, `iterationsMock = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md) | `delivery = hoisted`, `mock`, `mock`, `service = hoisted`, `mock`, `describe` |
| [IterationOutlook.test](modules/IterationOutlook.test.md) | `mock`, `describe` |
| [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md) | `mock`, `beforeEach`, `describe` |
| [InteractiveCalendar.test](modules/InteractiveCalendar.test.md) | `describe`, `describe` |
| [CapacitySection.test](modules/CapacitySection.test.md) | `mock`, `mock`, `mock`, `it`, `capacityApi = hoisted`, `mock`, `mock`, `mock`, `it`, `it`, `it` |
| [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md) | `team = hoisted`, `planning = hoisted`, `mock`, `mock`, `beforeEach`, `describe` |
| [TeamForm.test](modules/TeamForm.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamList.test](modules/TeamList.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [Button.test](modules/Button.test.md) | `describe` |
| [Button](modules/Button.md) | `Button = forwardRef` |
| [ButtonLink.test](modules/ButtonLink.test.md) | `describe`, `describe` |
| [ButtonLink](modules/ButtonLink.md) | `ButtonLink = forwardRef` |
| [Checkbox](modules/Checkbox.md) | `Checkbox = forwardRef` |
| [Input.test](modules/Input.test.md) | `describe` |
| [Input](modules/Input.md) | `Input = forwardRef` |
| [Select.test](modules/Select.test.md) | `describe` |
| [Select](modules/Select.md) | `Select = forwardRef` |
| [Textarea](modules/Textarea.md) | `Textarea = forwardRef` |
| [dialogLayer](modules/dialogLayer.md) | `focusableSelector = join` |
| [formControlLabels.test](modules/formControlLabels.test.md) | `root = resolve`, `LABEL_WRAPPERS = Set`, `it` |
| [iconButtonTooltips.test](modules/iconButtonTooltips.test.md) | `root = resolve`, `it` |
| [ToastProvider.test](modules/ToastProvider.test.md) | `describe` |
| [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md) | `afterEach`, `it`, `it` |
| [toast](modules/toast.md) | `ToastContext = createContext` |
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md) | `t = bind` |
| [TaskEditDrawer.test](modules/TaskEditDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it` |
| [UnscheduledTasks.test](modules/UnscheduledTasks.test.md) | `it`, `it`, `it`, `it` |
| [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `planningMock = hoisted`, `exportMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IterationForm.test](modules/IterationForm.test.md) | `planningMock = hoisted`, `mock`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `calendarServiceMock = hoisted`, `iterationStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppShell.test](modules/AppShell.test.md) | `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [AppSidebar.test](modules/AppSidebar.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [AppTopNav.test](modules/AppTopNav.test.md) | `planningSummaryMock = hoisted`, `triageServiceMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [BareLayout.test](modules/BareLayout.test.md) | `describe` |
| [CommandMenu.test](modules/CommandMenu.test.md) | `lookup = hoisted`, `mock`, `projects = hoisted`, `mock`, `savedViews = hoisted`, `mock`, `iterations = hoisted`, `mock`, `describe` |
| [ContextHelp.test](modules/ContextHelp.test.md) | `describe` |
| [ScopeBar.test](modules/ScopeBar.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [planProgressPlacement.test](modules/planProgressPlacement.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [shellViewport.test](modules/shellViewport.test.md) | `planningSummaryMock = hoisted`, `scopeServiceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe` |
| [CapacityIssueList.test](modules/CapacityIssueList.test.md) | `close = hoisted`, `mock`, `describe` |
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
| [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md) | `it` |
| [ProjectTaskTree.test](modules/ProjectTaskTree.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [ProjectTaskTree](modules/ProjectTaskTree.md) | `t = bind` |
| [RoadmapView.test](modules/RoadmapView.test.md) | `projectServiceMock = hoisted`, `mock`, `describe` |
| [TimeEntriesReport.test](modules/TimeEntriesReport.test.md) | `capability = hoisted`, `mock`, `it` |
| [projectDetailShared](modules/projectDetailShared.md) | `t = bind` |
| [projectStatusStyles.test](modules/projectStatusStyles.test.md) | `describe` |
| [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md) | `requestSourceServiceMock = hoisted`, `mock`, `describe` |
| [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md) | `t = bind` |
| [AdminAccessGate.test](modules/AdminAccessGate.test.md) | `mock`, `describe` |
| [AdminAccessPanel.test](modules/AdminAccessPanel.test.md) | `server = fn`, `describe` |
| [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md) | `describe` |
| [AdminMembersPanel.test](modules/AdminMembersPanel.test.md) | `describe` |
| [AgentAccessPanel.test](modules/AgentAccessPanel.test.md) | `agentAccessHookMock = hoisted`, `agentAccessStorageMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [AgentTeamStepList](modules/AgentTeamStepList.md) | `MANIFEST_STEPS = Set` |
| [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md) | `service = hoisted`, `mock`, `later = toISOString`, `describe` |
| [EffortModifierCard.test](modules/EffortModifierCard.test.md) | `describe` |
| [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md) | `adminAccessMock = hoisted`, `emailSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | `githubServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md) | `adminAccessMock = hoisted`, `outboundWebhookServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md) | `agentServiceMock = hoisted`, `mock`, `describe` |
| [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md) | `adminAccessMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md) | `adminAccessMock = hoisted`, `schedulingRulesServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SchedulingRulesSettings](modules/SchedulingRulesSettings.md) | `SETTINGS_ROW_ID = Symbol` |
| [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md) | `health = hoisted`, `mock`, `describe` |
| [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md) | `it`, `it`, `it` |
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | `mock`, `it` |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | `describe` |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | `describe` |
| [sharedUnlock](modules/sharedUnlock.md) | `SharedUnlockContext = createContext`, `SettingsReadOnlyContext = createContext` |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it` |
| [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md) | `describe`, `describe` |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe` |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | `dragState = hoisted`, `taskServiceMock = hoisted`, `teamServiceMock = hoisted`, `planningMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it`, `it` |
| [PipelineTaskEvidence](modules/PipelineTaskEvidence.md) | `RUN_STATUSES = Set`, `MODEL_TRUST_STATES = Set` |
| [PipelineView](modules/PipelineView.md) | `HUMAN_GATED_STAGES = Set` |
| [QuickCapture.test](modules/QuickCapture.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it` |
| [SavedViewsControl](modules/SavedViewsControl.md) | `t = bind` |
| [StoppedWork.test](modules/StoppedWork.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md) | `describe` |
| [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md) | `t = bind` |
| [TaskBriefEditor.test](modules/TaskBriefEditor.test.md) | `describe` |
| [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskBulkReassign.test](modules/TaskBulkReassign.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskDependencySelector](modules/TaskDependencySelector.md) | `t = bind` |
| [TaskDiscussion.test](modules/TaskDiscussion.test.md) | `service = hoisted`, `mock`, `describe` |
| [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it`, `it.each(['labels', 'brief', 'effort'])`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.focusField.test](modules/TaskForm.focusField.test.md) | `api = hoisted`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `service = hoisted`, `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `task = fixture`, `other = fixture`, `beforeEach`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md) | `service = hoisted`, `mock`, `mock`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `service = hoisted`, `mock`, `mock`, `onNavigate = fn`, `describe`, `it`, `describe`, `describe`, `describe`, `it` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `catalogMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `apiMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe`, `describe`, `describe` |
| [TriageList.test](modules/TriageList.test.md) | `describe` |
| [triageUtils](modules/triageUtils.md) | `t = bind` |
| [FilterBar.test](modules/FilterBar.test.md) | `describe` |
| [MasterProgress.test](modules/MasterProgress.test.md) | `describe` |
| [OverflowMenu.test](modules/OverflowMenu.test.md) | `describe` |
| [PageLayout.test](modules/PageLayout.test.md) | `describe` |
| [PageToolbar.layout.test](modules/PageToolbar.layout.test.md) | `css = readFileSync`, `describe` |
| [PageToolbar.test](modules/PageToolbar.test.md) | `describe` |
| [ViewSwitch.test](modules/ViewSwitch.test.md) | `describe` |
| [tone.test](modules/tone.test.md) | `describe` |
| [agentDispatch.test](modules/agentDispatch.test.md) | `describe` |
| [connectAgent.test](modules/connectAgent.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [connectAgent](modules/connectAgent.md) | `runtimeSpellings = Map`, `RESUMABLE = Set` |
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | `SECRET_FIELDS = Set` |
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe`, `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
| [runtimeOfMember.test](modules/runtimeOfMember.test.md) | `describe` |
| [statusScopes.test](modules/statusScopes.test.md) | `describe` |
| [GetStartedFlow.test](modules/GetStartedFlow.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe` |
| [GetStartedPanel.test](modules/GetStartedPanel.test.md) | `server = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe` |
| [NextStepEmptyState.test](modules/NextStepEmptyState.test.md) | `progress = hoisted`, `mock`, `afterEach`, `describe` |
| [getStartedVisibility](modules/getStartedVisibility.md) | `useGetStartedVisibility = create` |
| [sampleProject.test](modules/sampleProject.test.md) | `mock`, `mock`, `queryClients = Set`, `beforeEach`, `afterEach`, `describe` |
| [sampleProjectStore](modules/sampleProjectStore.md) | `useSampleProject = create` |
| [setupReturn](modules/setupReturn.md) | `useSetupReturn = create` |
| [AccountMenu.test](modules/AccountMenu.test.md) | `service = hoisted`, `mock`, `team = hoisted`, `mock`, `topBarMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md) | `describe` |
| [IdentityProvider.test](modules/IdentityProvider.test.md) | `service = hoisted`, `mock`, `describe` |
| [StepUpPrompt.test](modules/StepUpPrompt.test.md) | `server = fn`, `describe` |
| [accountMenuRow](modules/accountMenuRow.md) | `AccountMenuRowContext = createContext` |
| [identityContext](modules/identityContext.md) | `IdentityContext = createContext` |
| [mutationFeedback.test](modules/mutationFeedback.test.md) | `describe` |
| [overviewSignals.test](modules/overviewSignals.test.md) | `describe`, `describe`, `describe`, `describe` |
| [overviewSignals](modules/overviewSignals.md) | `DONE_STATUSES = Set` |
| [planningMasters_masters.test](modules/planningMasters_masters.test.md) | `describe` |
| [planCheckpoints.test](modules/planCheckpoints.test.md) | `describe` |
| [planProgress.test](modules/planProgress.test.md) | `describe` |
| [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md) | `describe` |
| [planningNavigationInvalidation](modules/planningNavigationInvalidation.md) | `READINESS_INPUT_QUERY_ROOTS = Set` |
| [planningTaskIssues.test](modules/planningTaskIssues.test.md) | `describe`, `describe`, `describe` |
| [usePlanningReadiness.test](modules/usePlanningReadiness.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [taskViewParams.test](modules/taskViewParams.test.md) | `describe` |
| [backlogScope.test](modules/backlogScope.test.md) | `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [namedIteration.test](modules/namedIteration.test.md) | `describe` |
| [planningLinks.test](modules/planningLinks.test.md) | `iterationServiceMock = hoisted`, `planShareServiceMock = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |
| [planningScope.test](modules/planningScope.test.md) | `serviceMocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [scopeStore](modules/scopeStore.md) | `migrateLegacyIterationStorage`, `useScopeStore = create<ScopeStore>()` |
| [scopedPages.test](modules/scopedPages.test.md) | `iterationServiceMock = hoisted`, `ganttServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [useScopeLink.test](modules/useScopeLink.test.md) | `describe` |
| [useWorkScope.test](modules/useWorkScope.test.md) | `iterationServiceMock = hoisted`, `mock`, `describe` |
| [workScope.test](modules/workScope.test.md) | `describe`, `describe`, `describe` |
| [taskTransitions.test](modules/taskTransitions.test.md) | `it` |
| [useLiveWindow.test](modules/useLiveWindow.test.md) | `it`, `it.each([0, -1, NaN, undefined])`, `it`, `it`, `it` |
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | `cases = flatMap`, `it.each(cases)`, `it.each(['plan-assignment', 'plan-schedule-workloads'])` |
| [workQueryFreshness](modules/workQueryFreshness.md) | `WORKSPACE_QUERY_POLICIES = fromEntries` |
| [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md) | `it.each(['hidden', 'disabled', 'unauthorized', 'too-many-pages'])`, `it`, `it`, `it`, `it` |
| [useAdminView.test](modules/useAdminView.test.md) | `describe` |
| [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md) | `describe` |
| [emptyStates.test](modules/emptyStates.test.md) | `describe` |
| [englishNames.test](modules/englishNames.test.md) | `describe` |
| [formatsAndWording.test](modules/formatsAndWording.test.md) | `english = flatten`, `describe` |
| [i18n.test](modules/i18n.test.md) | `describe` |
| [planWork.test](modules/planWork.test.md) | `describe` |
| [russianNames.test](modules/russianNames.test.md) | `ALLOWED_STRINGS = Set`, `describe` |
| [seedDisplay.test](modules/seedDisplay.test.md) | `describe` |
| [workflowVocabulary.test](modules/workflowVocabulary.test.md) | `describe` |
| [src_main](modules/src_main.md) | `queryClient = QueryClient`, `router = createBrowserRouter`, `render` |
| [CalendarRedirect.test](modules/CalendarRedirect.test.md) | `it` |
| [LegacyRedirect.test](modules/LegacyRedirect.test.md) | `describe` |
| [destinations.test](modules/destinations.test.md) | `describe`, `describe`, `describe`, `describe` |
| [destinations](modules/destinations.md) | `DESTINATIONS = flatMap` |
| [helpContexts.test](modules/helpContexts.test.md) | `describe` |
| [legacyPaths.check.test](modules/legacyPaths.check.test.md) | `describe` |
| [legacyPaths](modules/legacyPaths.md) | `CURRENT_PATHS = Set` |
| [scopeParams.check.test](modules/scopeParams.check.test.md) | `describe`, `describe`, `describe` |
| [workspaces.test](modules/workspaces.test.md) | `describe` |
| [AnalyticsPage.test](modules/AnalyticsPage.test.md) | `metrics = hoisted`, `usage = hoisted`, `iterationServiceMock = hoisted`, `projectServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [GanttPage.test](modules/GanttPage.test.md) | `ganttServiceMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [LandingPage.test](modules/LandingPage.test.md) | `it`, `it` |
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it` |
| [NativeConnectionPage.test](modules/NativeConnectionPage.test.md) | `service = hoisted`, `mock`, `request = repeat`, `describe` |
| [OverviewPage.test](modules/OverviewPage.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `useAgentAccessMock = hoisted`, `mock`, `useKeylessReaderMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [PlanIterations.test](modules/PlanIterations.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [PlanPage.test](modules/PlanPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `scheduleReady = summary`, `describe`, `describe` |
| [PlanSharePage.test](modules/PlanSharePage.test.md) | `planShareServiceMock = hoisted`, `mock`, `describe` |
| [ProjectDetailPage.test](modules/ProjectDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it` |
| [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each([
    ['closed', [task(1, 'closed'), task(2, 'closed')]],
    ['resolved', [task(1, 'resolved')]],
    ['canceled', [task(1, 'active', 'canceled')]],
    ['superseded', [task(1, 'planned', 'superseded')]],
    ['empty', []],
])`, `it`, `it.each([
    ['en', 1, '1 linked task still needs resolution.'],
    ['en', 2, '2 linked tasks still need resolution.'],
    ['ru', 1, '1 связанная задача ещё требует решения.'],
    ['ru', 2, '2 связанные задачи ещё требуют решения.'],
    ['ru', 5, '5 связанных задач ещё требуют решения.'],
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)`, `it`, `it`, `it`, `it`, `it`, `it` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `passStyles = Map`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.refusal.test](modules/agentService.refusal.test.md) | `ended = fn`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api.stepUp.test](modules/api.stepUp.test.md) | `server = fn`, `describe`, `describe` |
| [api](modules/api.md) | `removeLegacyAdminApiKey`, `api = create`, `use`, `use` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [stepUp](modules/stepUp.md) | `listeners = Set` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `configure`, `afterEach` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [copyText.test](modules/copyText.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
| [vitest.config](modules/vitest.config.md) | `workerCap = parseInt` |
| [build_agent_skills](modules/build_agent_skills.md) | `SEMVER_RE = re.compile`, `SKILL_NAME_RE = re.compile`, `COMPATIBILITY_RE = re.compile`, `MARKDOWN_LINK_RE = re.compile`, `URL_RE = re.compile` |
| [build_frontend_image_identity](modules/build_frontend_image_identity.md) | `[artifactRootArg, sourceRevision, outputArg] = slice`, `artifactRoot = resolve`, `output = resolve`, `digest = createHash` |
| [android_web_peer](modules/android_web_peer.md) | `[origin, task, nonce] = slice`, `on`, `on` |
| [apt_runtime](modules/apt_runtime.md) | `UNUSED_RUNNER_HOSTS = frozenset` |
| [browser_managed_work](modules/browser_managed_work.md) | `on`, `on` |
| [browser_performance](modules/browser_performance.md) | `on` |
| [browser_write_readback](modules/browser_write_readback.md) | `on` |
| [check_markdown_links](modules/check_markdown_links.md) | `LINK_PATTERN = re.compile` |
| [check_postgresql_documentation](modules/check_postgresql_documentation.md) | `sys.path.insert`, `DOCUMENTS = tuple`, `LINK_PATTERN = re.compile`, `SHELL_FENCE_PATTERN = re.compile`, `LIVE_SQLITE_COPY_PATTERN = re.compile` |
| [classify_change_scope](modules/classify_change_scope.md) | `sys.path.insert`, `CLASSIFIED_EVENTS = frozenset` |
| [select_backend_tests](modules/select_backend_tests.md) | `WIKI_DIR = PurePosixPath`, `TEST_ROOT = PurePosixPath`, `SHARED_FILES = frozenset`, `SHARED_NAMES = frozenset`, `ROOT_PACKAGES = frozenset`, `GENERIC_NAMES = frozenset`, `_TOKEN = re.compile` |
| [serve_disposable_oidc](modules/serve_disposable_oidc.md) | `url = assert_safe_test_database_url`, `issuer = os.environ.get`, `key = rsa.generate_private_key`, `jwk = json.loads`, `jwk['kid'] = 'disposable-key'`, `app = FastAPI` |
| [test_apt_runtime](modules/test_apt_runtime.md) | `sys.path.insert` |
| [test_check_markdown_links](modules/test_check_markdown_links.md) | `sys.path.insert` |
| [test_ci_runtime](modules/test_ci_runtime.md) | `sys.path.insert` |
| [test_classify_change_scope](modules/test_classify_change_scope.md) | `sys.path.insert` |
| [test_native_runtimes](modules/test_native_runtimes.md) | `sys.path.insert` |
| [test_select_backend_tests](modules/test_select_backend_tests.md) | `sys.path.insert` |
| [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md) | `sys.path.insert` |
| [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md) | `WIKI_DIRECTORY = Path` |
| [start_demo_workspace](modules/start_demo_workspace.md) | `sys.path.insert` |
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
| [explorer_cards](modules/explorer_cards.md) | `DEFAULT_CARDS = Path(__file__).with_name` |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | `sys.path.insert` |
| [record_release_deployment](modules/record_release_deployment.md) | `ENVIRONMENT_PATTERN = re.compile`, `REVISION_PATTERN = re.compile`, `DIGEST_PATTERN = re.compile`, `RECOVERY_POINT_PATTERN = re.compile` |
| [seed_adoption_env](modules/seed_adoption_env.md) | `NAME = re.compile` |

## Factory / wiring

<!-- Heuristic, name-based detection of app-factory / wiring functions. -->

| Function | Kind | Module |
|----------|------|--------|
| `create_agent_assignment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_binding` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_model_catalog_entry` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_agent_project_update` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_iteration` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_milestone` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_profile` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_project` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_team_member` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_planning_vacation` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_project_backlog_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_release_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_request_source_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_github_link` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_task_routing_assessment` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_triage_item` | factory | [mcp_agent_tools](modules/mcp_agent_tools.md) |
| `create_mcp_http_app` | factory | [mcp_server](modules/mcp_server.md) |
| `create_mcp_server` | factory | [mcp_server](modules/mcp_server.md) |
| `create_agent_actor` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_assignment` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_project_update` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_task` | factory | [routers_agent](modules/routers_agent.md) |
| `create_agent_model_binding` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_agent_model_catalog_entry` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_model_card` | factory | [agent_catalog](modules/agent_catalog.md) |
| `create_iteration` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_task` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_planning_triage_item` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_profile` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_project_milestone` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_task_routing_assessment` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_team_member` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_vacation` | factory | [routers_agent_planning](modules/routers_agent_planning.md) |
| `create_calendar` | factory | [calendars](modules/calendars.md) |
| `create_absence` | factory | [routers_capacity](modules/routers_capacity.md) |
| `create_task_comment` | factory | [routers_discussion](modules/routers_discussion.md) |
| `create_github_status_automation_rule` | factory | [routers_github](modules/routers_github.md) |
| `create_web_intake_item` | factory | [routers_intake](modules/routers_intake.md) |
| `create_iteration` | factory | [iterations](modules/iterations.md) |
| `create_iteration_series` | factory | [iterations](modules/iterations.md) |
| `create_label` | factory | [labels](modules/labels.md) |
| `create_label_group` | factory | [labels](modules/labels.md) |
| `create_outbound_webhook_target` | factory | [outbound_webhooks](modules/outbound_webhooks.md) |
| `create_plan_share` | factory | [plan_shares](modules/plan_shares.md) |
| `create_initiative` | factory | [projects](modules/projects.md) |
| `create_project` | factory | [projects](modules/projects.md) |
| `create_project_milestone` | factory | [projects](modules/projects.md) |
| `create_project_release` | factory | [projects](modules/projects.md) |
| `create_project_update` | factory | [projects](modules/projects.md) |
| `create_request_source_link` | factory | [request_sources](modules/request_sources.md) |
| `create_saved_view` | factory | [saved_views](modules/saved_views.md) |
| `create_backlog_task` | factory | [routers_task_domain](modules/routers_task_domain.md) |
| `create_subtask` | factory | [tasks](modules/tasks.md) |
| `create_task` | factory | [tasks](modules/tasks.md) |
| `create_task_external_link` | factory | [tasks](modules/tasks.md) |
| `create_task_github_external_link` | factory | [tasks](modules/tasks.md) |
| `create_team_member` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile` | factory | [routers_team](modules/routers_team.md) |
| `create_team_member_profile_skill` | factory | [routers_team](modules/routers_team.md) |
| `create_template` | factory | [templates](modules/templates.md) |
| `create_entry` | factory | [time_entries](modules/time_entries.md) |
| `create_triage_item` | factory | [routers_triage](modules/routers_triage.md) |
| `setup_exception_handlers` | wiring | [exceptions](modules/exceptions.md) |
| `configure_database` | wiring | [conftest](modules/conftest.md) |
| `create_agent` | factory | [test_agent_admin_read](modules/test_agent_admin_read.md) |
| `create_agent` | factory | [test_agent_admin_session](modules/test_agent_admin_session.md) |
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
| `create_release` | factory | [test_release_deployments](modules/test_release_deployments.md) |
| `create_task` | factory | [test_task_routing_consistency](modules/test_task_routing_consistency.md) |
| `create_actor` | factory | [create_agent_actor](modules/create_agent_actor.md) |

## Notes

This page presents a static dependency projection. Lazy imports, conditional initialization, and runtime side effects can change the effective order.

The authority and command modules are cross-cutting runtime boundaries. Intentional late imports connect the model registry, task services, recovery and identity without treating static cycles as proof of runtime order. The extraction remains bounded; unsupported Kotlin/shell sources and unsupported YAML candidates require direct source evidence.

Task, brief, status and recovery services use deliberate late imports to share command ownership without eager initialization cycles. The triage draft projection invokes the canonical renderer at serialization time. Bounded UI detail remains separate from the full graph used for assigned execution and scheduling.

Recovery models register the task deletion hook; the task recovery helper imports TaskService lazily to reuse command version reservations. This keeps the model-registration side effect explicit without treating static import order as runtime execution order.

Database creation order is explicit in the initial Alembic revision and is separate from this module-import projection. PostgreSQL cyclic foreign keys are installed after all participating tables exist; SQLite creates the inline references without inserting application rows.

Delivery and discussion model imports register flush listeners. The command owner invokes delivery reconciliation and outbox enqueue after flushing and before commit; previews roll back the same work. Outbound dispatch imports the discussion sink lazily, and the sink uses the existing transport error type lazily to avoid eager initialization cycles. Typed transfer references remain present where aggregate constraints forbid staging them as null.

NativeSessionService reuses IdentityService session issuance and the command transaction owner. Native exchange locks the principal before its approving browser session to align with account revocation. The Android session and cookie implementation requires direct platform evidence because Kotlin extraction is unavailable in the configured analyzer.

The browser route registry exposes loader functions. React requests the corresponding page module when a destination is opened, so the static import diagram alone does not describe the browser’s initial bundle.
