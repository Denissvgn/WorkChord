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
92. [20261206_0052_supplier_accounts](modules/20261206_0052_supplier_accounts.md)
93. [20261206_0053_supplier_run_charges](modules/20261206_0053_supplier_run_charges.md)
94. [20261206_0054_supplier_model_settings](modules/20261206_0054_supplier_model_settings.md)
95. [20261206_0055_supplier_cost_limits](modules/20261206_0055_supplier_cost_limits.md)
96. [20261206_0056_iteration_model_targets](modules/20261206_0056_iteration_model_targets.md)
97. [query_limits](modules/query_limits.md)
98. [refusal_next_steps](modules/refusal_next_steps.md)
99. [runtime_telemetry](modules/runtime_telemetry.md)
100. [database_runtime](modules/database_runtime.md)
101. [app_maintenance](modules/app_maintenance.md)
102. [mutation_versions](modules/mutation_versions.md)
103. [schemas_agent_connect](modules/schemas_agent_connect.md)
104. [schemas_agent_planning](modules/schemas_agent_planning.md)
105. [agent_skill_bundle](modules/agent_skill_bundle.md)
106. [agent_team_setup](modules/agent_team_setup.md)
107. [schemas_autonomy](modules/schemas_autonomy.md)
108. [schemas_common](modules/schemas_common.md)
109. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
110. [delivery_metrics](modules/delivery_metrics.md)
111. [schemas_execution_usage](modules/schemas_execution_usage.md)
112. [import_review](modules/import_review.md)
113. [schemas_intake](modules/schemas_intake.md)
114. [schemas_label](modules/schemas_label.md)
115. [schemas_maintenance](modules/schemas_maintenance.md)
116. [manual_provenance](modules/manual_provenance.md)
117. [schemas_plan_share](modules/schemas_plan_share.md)
118. [planning_inputs](modules/planning_inputs.md)
119. [schemas_calendar](modules/schemas_calendar.md)
120. [schemas_review_evidence](modules/schemas_review_evidence.md)
121. [schemas_saved_view](modules/schemas_saved_view.md)
122. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
123. [schemas_session](modules/schemas_session.md)
124. [snapshot](modules/snapshot.md)
125. [schemas_supplier_quota](modules/schemas_supplier_quota.md)
126. [schemas_system_settings](modules/schemas_system_settings.md)
127. [schemas_email_settings](modules/schemas_email_settings.md)
128. [schemas_task_domain](modules/schemas_task_domain.md)
129. [schemas_task_replacement](modules/schemas_task_replacement.md)
130. [task_routing](modules/task_routing.md)
131. [schemas_task_brief](modules/schemas_task_brief.md)
132. [schemas_llm](modules/schemas_llm.md)
133. [schemas_team](modules/schemas_team.md)
134. [schemas_template](modules/schemas_template.md)
135. [schemas_time_entry](modules/schemas_time_entry.md)
136. [time_report](modules/time_report.md)
137. [schemas_work_metrics](modules/schemas_work_metrics.md)
138. [schemas_iteration](modules/schemas_iteration.md)
139. [schemas_project](modules/schemas_project.md)
140. [schemas_release](modules/schemas_release.md)
141. [security](modules/security.md)
142. [server_features](modules/server_features.md)
143. [agent_routing_policy](modules/agent_routing_policy.md)
144. [agent_routing](modules/agent_routing.md)
145. [schemas_model_card](modules/schemas_model_card.md)
146. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
147. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
148. [agent_routing_rollout](modules/agent_routing_rollout.md)
149. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
150. [routers_agent_connect](modules/routers_agent_connect.md)
151. [agent_team_credentials](modules/agent_team_credentials.md)
152. [bounded_scope_reads](modules/bounded_scope_reads.md)
153. [import_review_service](modules/import_review_service.md)
154. [language_service](modules/language_service.md)
155. [plan_checkpoints](modules/plan_checkpoints.md)
156. [planning_input_context](modules/planning_input_context.md)
157. [planning_issues](modules/planning_issues.md)
158. [scheduling_rules_service](modules/scheduling_rules_service.md)
159. [upgrade_service](modules/upgrade_service.md)
160. [upgrade](modules/upgrade.md)
161. [settings_read](modules/settings_read.md)
162. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
163. [sql_semantics](modules/sql_semantics.md)
164. [exceptions](modules/exceptions.md)
165. [github_links](modules/github_links.md)
166. [schemas_github](modules/schemas_github.md)
167. [text_similarity](modules/text_similarity.md)
168. [time](modules/time.md)
169. [observability](modules/observability.md)
170. [app_database](modules/app_database.md)
171. [models_autonomy](modules/models_autonomy.md)
172. [models_calendar](modules/models_calendar.md)
173. [models_capacity](modules/models_capacity.md)
174. [models_database_migration](modules/models_database_migration.md)
175. [models_delivery_dependency](modules/models_delivery_dependency.md)
176. [models_discussion](modules/models_discussion.md)
177. [models_execution_usage](modules/models_execution_usage.md)
178. [models_external_link](modules/models_external_link.md)
179. [models_github](modules/models_github.md)
180. [models_identity](modules/models_identity.md)
181. [models_iteration](modules/models_iteration.md)
182. [models_label](modules/models_label.md)
183. [models_maintenance](modules/models_maintenance.md)
184. [native_connection](modules/native_connection.md)
185. [models_outbound_webhook](modules/models_outbound_webhook.md)
186. [models_plan_share](modules/models_plan_share.md)
187. [models_release](modules/models_release.md)
188. [models_project](modules/models_project.md)
189. [models_request_source](modules/models_request_source.md)
190. [models_routing_calibration](modules/models_routing_calibration.md)
191. [models_routing_qualification](modules/models_routing_qualification.md)
192. [models_runtime_observation](modules/models_runtime_observation.md)
193. [models_saved_view](modules/models_saved_view.md)
194. [models_supplier_quota](modules/models_supplier_quota.md)
195. [models_system_settings](modules/models_system_settings.md)
196. [models_task](modules/models_task.md)
197. [recovery](modules/recovery.md)
198. [models_task_brief](modules/models_task_brief.md)
199. [task_merge_approval](modules/task_merge_approval.md)
200. [models_task_postponement](modules/models_task_postponement.md)
201. [models_task_replacement](modules/models_task_replacement.md)
202. [task_status_log](modules/task_status_log.md)
203. [team_member](modules/team_member.md)
204. [models_agent](modules/models_agent.md)
205. [delivery_observation](modules/delivery_observation.md)
206. [models_model_card](modules/models_model_card.md)
207. [task_acceptance](modules/task_acceptance.md)
208. [models_template](modules/models_template.md)
209. [models_time_entry](modules/models_time_entry.md)
210. [models_triage](modules/models_triage.md)
211. [user_session](modules/user_session.md)
212. [models___init__](modules/models___init__.md)
213. [catalog](modules/catalog.md)
214. [database_migration_canonical](modules/database_migration_canonical.md)
215. [source](modules/source.md)
216. [transfer](modules/transfer.md)
217. [cli_database_migration](modules/cli_database_migration.md)
218. [database_migration___init__](modules/database_migration___init__.md)
219. [migrations_env](modules/migrations_env.md)
220. [accepted_prerequisites](modules/accepted_prerequisites.md)
221. [admin_elevation](modules/admin_elevation.md)
222. [admin_key_usage](modules/admin_key_usage.md)
223. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
224. [calendar_rules](modules/calendar_rules.md)
225. [calendar_service](modules/calendar_service.md)
226. [calendars](modules/calendars.md)
227. [capacity_adjustments](modules/capacity_adjustments.md)
228. [capacity_service](modules/capacity_service.md)
229. [routers_capacity](modules/routers_capacity.md)
230. [delivery_dependency_service](modules/delivery_dependency_service.md)
231. [delivery_merge_gate](modules/delivery_merge_gate.md)
232. [delivery_metrics_service](modules/delivery_metrics_service.md)
233. [dependency_order](modules/dependency_order.md)
234. [discussion_service](modules/discussion_service.md)
235. [execution_planning_window](modules/execution_planning_window.md)
236. [allocation_removal](modules/allocation_removal.md)
237. [identity_service](modules/identity_service.md)
238. [import_planning_service](modules/import_planning_service.md)
239. [iteration_date_move](modules/iteration_date_move.md)
240. [iteration_service](modules/iteration_service.md)
241. [iterations](modules/iterations.md)
242. [label_service](modules/label_service.md)
243. [labels](modules/labels.md)
244. [manual_provenance_service](modules/manual_provenance_service.md)
245. [native_session_service](modules/native_session_service.md)
246. [release_deployment_service](modules/release_deployment_service.md)
247. [saved_view_service](modules/saved_view_service.md)
248. [session_service](modules/session_service.md)
249. [http_authority](modules/http_authority.md)
250. [routers_identity](modules/routers_identity.md)
251. [saved_views](modules/saved_views.md)
252. [routers_session](modules/routers_session.md)
253. [supplier_quota_service](modules/supplier_quota_service.md)
254. [quota_planning](modules/quota_planning.md)
255. [supplier_capacity_service](modules/supplier_capacity_service.md)
256. [supplier_limit_service](modules/supplier_limit_service.md)
257. [supplier_run_service](modules/supplier_run_service.md)
258. [task_context_revision_service](modules/task_context_revision_service.md)
259. [task_display_state](modules/task_display_state.md)
260. [task_hierarchy_service](modules/task_hierarchy_service.md)
261. [task_postponement_service](modules/task_postponement_service.md)
262. [task_reactivation_service](modules/task_reactivation_service.md)
263. [task_recovery_service](modules/task_recovery_service.md)
264. [task_review_projection](modules/task_review_projection.md)
265. [task_brief_service](modules/task_brief_service.md)
266. [task_domain_service](modules/task_domain_service.md)
267. [task_replacement_service](modules/task_replacement_service.md)
268. [task_root_blocker_service](modules/task_root_blocker_service.md)
269. [task_routing_service](modules/task_routing_service.md)
270. [task_timeline_service](modules/task_timeline_service.md)
271. [team_service](modules/team_service.md)
272. [routers_team](modules/routers_team.md)
273. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
274. [snapshot_service](modules/snapshot_service.md)
275. [plan_share_service](modules/plan_share_service.md)
276. [plan_shares](modules/plan_shares.md)
277. [template_service](modules/template_service.md)
278. [templates](modules/templates.md)
279. [time_entry_service](modules/time_entry_service.md)
280. [time_report_service](modules/time_report_service.md)
281. [services_work_metrics](modules/services_work_metrics.md)
282. [capacity_transfers](modules/capacity_transfers.md)
283. [import_parser](modules/import_parser.md)
284. [url_policy](modules/url_policy.md)
285. [schemas_external_link](modules/schemas_external_link.md)
286. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
287. [schemas_request_source](modules/schemas_request_source.md)
288. [review_provenance](modules/review_provenance.md)
289. [system_settings_service](modules/system_settings_service.md)
290. [routers_system_settings](modules/routers_system_settings.md)
291. [email_settings_service](modules/email_settings_service.md)
292. [routers_email_settings](modules/routers_email_settings.md)
293. [notification_service](modules/notification_service.md)
294. [outbound_webhook_service](modules/outbound_webhook_service.md)
295. [worker](modules/worker.md)
296. [outbound_webhooks](modules/outbound_webhooks.md)
297. [external_link_service](modules/external_link_service.md)
298. [github_status_service](modules/github_status_service.md)
299. [github_reconciliation_service](modules/github_reconciliation_service.md)
300. [request_source_service](modules/request_source_service.md)
301. [request_sources](modules/request_sources.md)
302. [project_service](modules/project_service.md)
303. [task_status_service](modules/task_status_service.md)
304. [source_link_policy](modules/source_link_policy.md)
305. [schemas_task](modules/schemas_task.md)
306. [schemas_gantt](modules/schemas_gantt.md)
307. [schemas_task_postponement](modules/schemas_task_postponement.md)
308. [task_detail](modules/task_detail.md)
309. [schemas_triage](modules/schemas_triage.md)
310. [schemas___init__](modules/schemas___init__.md)
311. [schemas_agent](modules/schemas_agent.md)
312. [agent_run_read](modules/agent_run_read.md)
313. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
314. [agent_readiness](modules/agent_readiness.md)
315. [agent_definition_gaps](modules/agent_definition_gaps.md)
316. [llm_service](modules/llm_service.md)
317. [merge_approval_service](modules/merge_approval_service.md)
318. [runtime_observation_service](modules/runtime_observation_service.md)
319. [task_detail_service](modules/task_detail_service.md)
320. [task_import_service](modules/task_import_service.md)
321. [task_service](modules/task_service.md)
322. [export](modules/export.md)
323. [snapshots](modules/snapshots.md)
324. [agent_routing_observability](modules/agent_routing_observability.md)
325. [agent_service](modules/agent_service.md)
326. [iteration_publish](modules/iteration_publish.md)
327. [iteration_dispatch](modules/iteration_dispatch.md)
328. [iteration_release](modules/iteration_release.md)
329. [iteration_review](modules/iteration_review.md)
330. [iteration_supervisor](modules/iteration_supervisor.md)
331. [agent_skill_bundles](modules/agent_skill_bundles.md)
332. [agent_dispatchability](modules/agent_dispatchability.md)
333. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
334. [agent_routing_service](modules/agent_routing_service.md)
335. [agent_team_setup_service](modules/agent_team_setup_service.md)
336. [demo_workspace](modules/demo_workspace.md)
337. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
338. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
339. [execution_reconciliation](modules/execution_reconciliation.md)
340. [execution_usage_service](modules/execution_usage_service.md)
341. [routers_task_domain](modules/routers_task_domain.md)
342. [delivery_dependencies](modules/delivery_dependencies.md)
343. [routers_discussion](modules/routers_discussion.md)
344. [time_entries](modules/time_entries.md)
345. [agent_run_read_service](modules/agent_run_read_service.md)
346. [github_status_automation_service](modules/github_status_automation_service.md)
347. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
348. [maintenance_window_service](modules/maintenance_window_service.md)
349. [maintenance_windows](modules/maintenance_windows.md)
350. [model_card_service](modules/model_card_service.md)
351. [release_service](modules/release_service.md)
352. [projects](modules/projects.md)
353. [project_github_repository_service](modules/project_github_repository_service.md)
354. [services_review_evidence](modules/services_review_evidence.md)
355. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
356. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
357. [scheduler_service](modules/scheduler_service.md)
358. [routers_gantt](modules/routers_gantt.md)
359. [routers_llm](modules/routers_llm.md)
360. [agent_planning_service](modules/agent_planning_service.md)
361. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
362. [retained_planning_output](modules/retained_planning_output.md)
363. [triage_service](modules/triage_service.md)
364. [routers_triage](modules/routers_triage.md)
365. [agent_work_service](modules/agent_work_service.md)
366. [mcp_agent_tools](modules/mcp_agent_tools.md)
367. [mcp_server](modules/mcp_server.md)
368. [routers_agent](modules/routers_agent.md)
369. [routers_agent_planning](modules/routers_agent_planning.md)
370. [agent_catalog](modules/agent_catalog.md)
371. [supplier_accounts](modules/supplier_accounts.md)
372. [github_webhook_service](modules/github_webhook_service.md)
373. [routers_github](modules/routers_github.md)
374. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
375. [tasks](modules/tasks.md)
376. [web_intake_service](modules/web_intake_service.md)
377. [routers_intake](modules/routers_intake.md)
378. [app_main](modules/app_main.md)
379. [routers___init__](modules/routers___init__.md)
380. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
381. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
382. [test_server_acceptance](modules/test_server_acceptance.md)
383. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
384. [test_work_package_service](modules/test_work_package_service.md)
385. [test_database_configuration](modules/test_database_configuration.md)
386. [test_deployment_topology](modules/test_deployment_topology.md)
387. [test_observability](modules/test_observability.md)
388. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
389. [test_query_boundaries](modules/test_query_boundaries.md)
390. [test_runtime_policy](modules/test_runtime_policy.md)
391. [test_schema_behavior](modules/test_schema_behavior.md)
392. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
393. [test_cutover_evidence](modules/test_cutover_evidence.md)
394. [test_documentation_boundary](modules/test_documentation_boundary.md)
395. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
396. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
397. [test_source_preflight](modules/test_source_preflight.md)
398. [test_transfer_catalog](modules/test_transfer_catalog.md)
399. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
400. [0001_wave0_probe](modules/0001_wave0_probe.md)
401. [test_admin_key_usage_migration](modules/test_admin_key_usage_migration.md)
402. [test_admin_step_up_migration](modules/test_admin_step_up_migration.md)
403. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
404. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
405. [test_initial_schema](modules/test_initial_schema.md)
406. [test_model_cards_migration](modules/test_model_cards_migration.md)
407. [test_project_github_repositories_migration](modules/test_project_github_repositories_migration.md)
408. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
409. [test_release_deployment_migration](modules/test_release_deployment_migration.md)
410. [test_release_move_archive_migration](modules/test_release_move_archive_migration.md)
411. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
412. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
413. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
414. [test_run_harness_session_migration](modules/test_run_harness_session_migration.md)
415. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
416. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
417. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
418. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
419. [test_workspace_admin_grant_migration](modules/test_workspace_admin_grant_migration.md)
420. [test_android_cleanup](modules/test_android_cleanup.md)
421. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
422. [test_load_tooling](modules/test_load_tooling.md)
423. [test_local_baseline](modules/test_local_baseline.md)
424. [test_routing_evidence](modules/test_routing_evidence.md)
425. [support_database](modules/support_database.md)
426. [database_shards](modules/database_shards.md)
427. [delivery](modules/delivery.md)
428. [factories](modules/factories.md)
429. [faults](modules/faults.md)
430. [iteration_cli_child](modules/iteration_cli_child.md)
431. [legacy_iteration](modules/legacy_iteration.md)
432. [test_allocation_identity](modules/test_allocation_identity.md)
433. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
434. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
435. [test_profile_identity](modules/test_profile_identity.md)
436. [merge](modules/merge.md)
437. [runtime_peer](modules/runtime_peer.md)
438. [schema](modules/schema.md)
439. [support___init__](modules/support___init__.md)
440. [conftest](modules/conftest.md)
441. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
442. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
443. [test_project_identity](modules/test_project_identity.md)
444. [test_project_identity_scope](modules/test_project_identity_scope.md)
445. [test_populated_history_migration](modules/test_populated_history_migration.md)
446. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
447. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
448. [transactions](modules/transactions.md)
449. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
450. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
451. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
452. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
453. [test_agent_routing_data](modules/test_agent_routing_data.md)
454. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
455. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
456. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
457. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
458. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
459. [test_agent_routing_service](modules/test_agent_routing_service.md)
460. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
461. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
462. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
463. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
464. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
465. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
466. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
467. [test_authority_migrations](modules/test_authority_migrations.md)
468. [test_capacity_contract](modules/test_capacity_contract.md)
469. [test_client_contract](modules/test_client_contract.md)
470. [test_database_harness](modules/test_database_harness.md)
471. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
472. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
473. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
474. [test_agent_team_setup](modules/test_agent_team_setup.md)
475. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
476. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
477. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
478. [test_agent_team_runtime_identity_settle](modules/test_agent_team_runtime_identity_settle.md)
479. [test_analytics_scopes](modules/test_analytics_scopes.md)
480. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
481. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
482. [test_demo_workspace](modules/test_demo_workspace.md)
483. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
484. [test_deployment_configuration](modules/test_deployment_configuration.md)
485. [test_deployment_record](modules/test_deployment_record.md)
486. [test_effective_deferral](modules/test_effective_deferral.md)
487. [test_execution_usage](modules/test_execution_usage.md)
488. [test_execution_working_dates](modules/test_execution_working_dates.md)
489. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
490. [test_github_reconciliation](modules/test_github_reconciliation.md)
491. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
492. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
493. [test_github_release_publication](modules/test_github_release_publication.md)
494. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
495. [test_intake_source_link](modules/test_intake_source_link.md)
496. [test_iteration_hooks](modules/test_iteration_hooks.md)
497. [test_iteration_profiles](modules/test_iteration_profiles.md)
498. [test_iteration_publish](modules/test_iteration_publish.md)
499. [test_iteration_release](modules/test_iteration_release.md)
500. [test_iteration_review](modules/test_iteration_review.md)
501. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
502. [test_iteration_supervisor_prerequisites](modules/test_iteration_supervisor_prerequisites.md)
503. [test_iteration_watch](modules/test_iteration_watch.md)
504. [test_managed_authority](modules/test_managed_authority.md)
505. [test_admin_step_up](modules/test_admin_step_up.md)
506. [test_agent_admin_read](modules/test_agent_admin_read.md)
507. [test_agent_admin_read_mcp](modules/test_agent_admin_read_mcp.md)
508. [test_agent_admin_session](modules/test_agent_admin_session.md)
509. [test_allocation_recovery](modules/test_allocation_recovery.md)
510. [test_assignment_paging](modules/test_assignment_paging.md)
511. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
512. [test_closed_acceptance_record](modules/test_closed_acceptance_record.md)
513. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
514. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
515. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
516. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
517. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
518. [test_metric_matches](modules/test_metric_matches.md)
519. [test_mobile_contract](modules/test_mobile_contract.md)
520. [test_model_card_explorer_converter](modules/test_model_card_explorer_converter.md)
521. [test_model_cards](modules/test_model_cards.md)
522. [test_model_cards_rules](modules/test_model_cards_rules.md)
523. [test_mutation_versions](modules/test_mutation_versions.md)
524. [test_native_connections](modules/test_native_connections.md)
525. [test_observer_sessions](modules/test_observer_sessions.md)
526. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
527. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
528. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
529. [test_person_run_reads](modules/test_person_run_reads.md)
530. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
531. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
532. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
533. [test_plan_shares](modules/test_plan_shares.md)
534. [test_planning_input_context](modules/test_planning_input_context.md)
535. [test_planning_issues](modules/test_planning_issues.md)
536. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
537. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
538. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
539. [test_process_roles](modules/test_process_roles.md)
540. [test_profile_capacity](modules/test_profile_capacity.md)
541. [test_agent_definition_gaps](modules/test_agent_definition_gaps.md)
542. [test_agent_dispatchability](modules/test_agent_dispatchability.md)
543. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
544. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
545. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
546. [test_project_review_policy](modules/test_project_review_policy.md)
547. [test_project_working_timezone](modules/test_project_working_timezone.md)
548. [test_quota_planning](modules/test_quota_planning.md)
549. [test_readiness_detail](modules/test_readiness_detail.md)
550. [test_record_release_deployment](modules/test_record_release_deployment.md)
551. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
552. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
553. [test_release_deployments](modules/test_release_deployments.md)
554. [test_release_move_archive](modules/test_release_move_archive.md)
555. [test_review_harness_sessions](modules/test_review_harness_sessions.md)
556. [test_role_guidance_walkthrough](modules/test_role_guidance_walkthrough.md)
557. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
558. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
559. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
560. [test_run_harness_sessions](modules/test_run_harness_sessions.md)
561. [test_runner_lifecycle](modules/test_runner_lifecycle.md)
562. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
563. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
564. [test_runtime_observations](modules/test_runtime_observations.md)
565. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
566. [test_saved_view_service](modules/test_saved_view_service.md)
567. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
568. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
569. [test_iteration_dispatch_merge_prerequisites](modules/test_iteration_dispatch_merge_prerequisites.md)
570. [test_maintenance_window](modules/test_maintenance_window.md)
571. [test_schedule_refusal_explanation](modules/test_schedule_refusal_explanation.md)
572. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
573. [test_schedule_preview_allocation](modules/test_schedule_preview_allocation.md)
574. [test_schedule_working_date](modules/test_schedule_working_date.md)
575. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
576. [test_server_features](modules/test_server_features.md)
577. [test_settings_read_access](modules/test_settings_read_access.md)
578. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
579. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
580. [test_start_on_accepted_prerequisite](modules/test_start_on_accepted_prerequisite.md)
581. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
582. [test_supplier_quota](modules/test_supplier_quota.md)
583. [test_supplier_cost_limits](modules/test_supplier_cost_limits.md)
584. [test_supplier_run_charges](modules/test_supplier_run_charges.md)
585. [test_supplier_capacity](modules/test_supplier_capacity.md)
586. [test_task_domain](modules/test_task_domain.md)
587. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
588. [test_delivery_metrics](modules/test_delivery_metrics.md)
589. [test_human_work_queries](modules/test_human_work_queries.md)
590. [test_task_discussion](modules/test_task_discussion.md)
591. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
592. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
593. [test_task_pagination](modules/test_task_pagination.md)
594. [test_task_postponement](modules/test_task_postponement.md)
595. [test_planning_read_models](modules/test_planning_read_models.md)
596. [test_task_reactivation](modules/test_task_reactivation.md)
597. [test_task_root_blocker](modules/test_task_root_blocker.md)
598. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
599. [test_task_supersession](modules/test_task_supersession.md)
600. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
601. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
602. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
603. [test_review_provenance](modules/test_review_provenance.md)
604. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
605. [test_capacity_transfers](modules/test_capacity_transfers.md)
606. [test_current_workload_transport](modules/test_current_workload_transport.md)
607. [test_iteration_date_move](modules/test_iteration_date_move.md)
608. [test_iteration_closure](modules/test_iteration_closure.md)
609. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
610. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
611. [test_routing_preview_size](modules/test_routing_preview_size.md)
612. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
613. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
614. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
615. [test_release_disconnected_work](modules/test_release_disconnected_work.md)
616. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
617. [test_delivery_merge_gate](modules/test_delivery_merge_gate.md)
618. [test_execution_planning_window](modules/test_execution_planning_window.md)
619. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
620. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
621. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
622. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
623. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
624. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
625. [test_release_review_verdicts](modules/test_release_review_verdicts.md)
626. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
627. [test_strict_delivery_evidence](modules/test_strict_delivery_evidence.md)
628. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
629. [test_task_replacement](modules/test_task_replacement.md)
630. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
631. [test_team_topology_read](modules/test_team_topology_read.md)
632. [test_terminal_task_states](modules/test_terminal_task_states.md)
633. [test_time_entries](modules/test_time_entries.md)
634. [test_time_reports](modules/test_time_reports.md)
635. [test_triage_required_fields](modules/test_triage_required_fields.md)
636. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
637. [test_unused_allocation](modules/test_unused_allocation.md)
638. [test_verification_preview_history](modules/test_verification_preview_history.md)
639. [test_verifier_presence](modules/test_verifier_presence.md)
640. [test_work_correctness](modules/test_work_correctness.md)
641. [test_work_delivery_links](modules/test_work_delivery_links.md)
642. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
643. [test_workspace_admin_authority](modules/test_workspace_admin_authority.md)
644. [test_admin_key_break_glass](modules/test_admin_key_break_glass.md)
645. [test_principal_roles_listing](modules/test_principal_roles_listing.md)
646. [role_lifecycle_example](modules/role_lifecycle_example.md)
647. [single-page-toolbar](modules/single-page-toolbar.md)
648. [eslint.config](modules/eslint.config.md)
649. [check-bundle-budget](modules/check-bundle-budget.md)
650. [check-query-feedback](modules/check-query-feedback.md)
651. [check-tailwind-classes](modules/check-tailwind-classes.md)
652. [check-task-selection-layout](modules/check-task-selection-layout.md)
653. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
654. [find-unused-exports](modules/find-unused-exports.md)
655. [adminUnlockOwnership.test](modules/adminUnlockOwnership.test.md)
656. [quotaPlanning](modules/quotaPlanning.md)
657. [Checkbox](modules/Checkbox.md)
658. [CollapsibleSection](modules/CollapsibleSection.md)
659. [DisabledReason](modules/DisabledReason.md)
660. [Input](modules/Input.md)
661. [Input.test](modules/Input.test.md)
662. [Select](modules/Select.md)
663. [Textarea](modules/Textarea.md)
664. [buttonStyles](modules/buttonStyles.md)
665. [Button](modules/Button.md)
666. [Button.test](modules/Button.test.md)
667. [ButtonLink](modules/ButtonLink.md)
668. [ButtonLink.test](modules/ButtonLink.test.md)
669. [dialogLayer](modules/dialogLayer.md)
670. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
671. [formControlLabels.test](modules/formControlLabels.test.md)
672. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
673. [leaveGuardBypass](modules/leaveGuardBypass.md)
674. [LiveWindowStatus](modules/LiveWindowStatus.md)
675. [WorkFreshness](modules/WorkFreshness.md)
676. [toast](modules/toast.md)
677. [ToastProvider](modules/ToastProvider.md)
678. [ToastProvider.test](modules/ToastProvider.test.md)
679. [unscheduledReason](modules/unscheduledReason.md)
680. [UnscheduledTasks](modules/UnscheduledTasks.md)
681. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
682. [LabelChip](modules/LabelChip.md)
683. [BrandMark](modules/BrandMark.md)
684. [ScopePicker](modules/ScopePicker.md)
685. [commandMenuEvents](modules/commandMenuEvents.md)
686. [setupGuideEvents](modules/setupGuideEvents.md)
687. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
688. [projectPortfolio](modules/projectPortfolio.md)
689. [AccessKeysSummary](modules/AccessKeysSummary.md)
690. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
691. [ConstraintsPanel](modules/ConstraintsPanel.md)
692. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
693. [WithheldValuesNote](modules/WithheldValuesNote.md)
694. [protectedQueryKeys](modules/protectedQueryKeys.md)
695. [settingsFieldLabels](modules/settingsFieldLabels.md)
696. [sharedUnlock](modules/sharedUnlock.md)
697. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
698. [AssigneeSelect](modules/AssigneeSelect.md)
699. [claimTime](modules/claimTime.md)
700. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
701. [SortableTaskItem](modules/SortableTaskItem.md)
702. [TaskCreateSections](modules/TaskCreateSections.md)
703. [TaskViewOptions](modules/TaskViewOptions.md)
704. [taskDraftStorage](modules/taskDraftStorage.md)
705. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
706. [taskRowValues](modules/taskRowValues.md)
707. [taskViewSession](modules/taskViewSession.md)
708. [useDraftDismissal](modules/useDraftDismissal.md)
709. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
710. [useTaskSelection](modules/useTaskSelection.md)
711. [ConnectionState](modules/ConnectionState.md)
712. [auditedChange](modules/auditedChange.md)
713. [roleAssignmentModes](modules/roleAssignmentModes.md)
714. [FilterBar](modules/FilterBar.md)
715. [InlineEmptyState](modules/InlineEmptyState.md)
716. [MasterProgress](modules/MasterProgress.md)
717. [MasterProgress.test](modules/MasterProgress.test.md)
718. [OverflowMenu](modules/OverflowMenu.md)
719. [PageLayout](modules/PageLayout.md)
720. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
721. [PageToolbar](modules/PageToolbar.md)
722. [PageToolbar.test](modules/PageToolbar.test.md)
723. [SectionCard](modules/SectionCard.md)
724. [SegmentedControl](modules/SegmentedControl.md)
725. [Select.test](modules/Select.test.md)
726. [StickyRail](modules/StickyRail.md)
727. [ViewSwitch](modules/ViewSwitch.md)
728. [index](modules/index.md)
729. [tone](modules/tone.md)
730. [projectStatusStyles](modules/projectStatusStyles.md)
731. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
732. [Pill](modules/Pill.md)
733. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
734. [tone.test](modules/tone.test.md)
735. [agentDispatch](modules/agentDispatch.md)
736. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
737. [connectAgent](modules/connectAgent.md)
738. [directoryModel](modules/directoryModel.md)
739. [connectAgent.test](modules/connectAgent.test.md)
740. [manifestLocations](modules/manifestLocations.md)
741. [manifestLocations.test](modules/manifestLocations.test.md)
742. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
743. [AgentTeamStepList](modules/AgentTeamStepList.md)
744. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
745. [runtimeOfMember.test](modules/runtimeOfMember.test.md)
746. [statusScopes](modules/statusScopes.md)
747. [statusScopes.test](modules/statusScopes.test.md)
748. [firstRunSteps](modules/firstRunSteps.md)
749. [getStartedVisibility](modules/getStartedVisibility.md)
750. [sampleProject.fixture](modules/sampleProject.fixture.md)
751. [sampleProjectStore](modules/sampleProjectStore.md)
752. [setupReturn](modules/setupReturn.md)
753. [ElevationComplete](modules/ElevationComplete.md)
754. [accountMenuRow](modules/accountMenuRow.md)
755. [adminState](modules/adminState.md)
756. [credentialRemount](modules/credentialRemount.md)
757. [identityContext](modules/identityContext.md)
758. [adminUnlockPath](modules/adminUnlockPath.md)
759. [useProjectEditAccess](modules/useProjectEditAccess.md)
760. [mutationFeedback](modules/mutationFeedback.md)
761. [overviewTaskThread](modules/overviewTaskThread.md)
762. [planningMasters_masters](modules/planningMasters_masters.md)
763. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
764. [planningReturn](modules/planningReturn.md)
765. [planCheckpoints](modules/planCheckpoints.md)
766. [planCheckpoints.test](modules/planCheckpoints.test.md)
767. [planningTaskIssues](modules/planningTaskIssues.md)
768. [atRiskReasons](modules/atRiskReasons.md)
769. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
770. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
771. [scheduleEvidence](modules/scheduleEvidence.md)
772. [useIterationPanels](modules/useIterationPanels.md)
773. [scopeStore](modules/scopeStore.md)
774. [taskTransitions](modules/taskTransitions.md)
775. [taskTransitions.test](modules/taskTransitions.test.md)
776. [useLiveWindow](modules/useLiveWindow.md)
777. [workQueryFreshness](modules/workQueryFreshness.md)
778. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
779. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
780. [useAdminAccess](modules/useAdminAccess.md)
781. [useAdminView](modules/useAdminView.md)
782. [AdminUnlockButton](modules/AdminUnlockButton.md)
783. [AdminViewIndicator](modules/AdminViewIndicator.md)
784. [ReadOnlySessionFieldset](modules/ReadOnlySessionFieldset.md)
785. [Modal](modules/Modal.md)
786. [ConfirmDialog](modules/ConfirmDialog.md)
787. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
788. [useConfirmDialog](modules/useConfirmDialog.md)
789. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
790. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
791. [AuditedChangeDialog](modules/AuditedChangeDialog.md)
792. [SlideOverDrawer](modules/SlideOverDrawer.md)
793. [useAdminView.test](modules/useAdminView.test.md)
794. [adminView](modules/adminView.md)
795. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
796. [emptyStates](modules/emptyStates.md)
797. [emptyStates.test](modules/emptyStates.test.md)
798. [firstRun](modules/firstRun.md)
799. [landing.en](modules/landing.en.md)
800. [landing.ru](modules/landing.ru.md)
801. [literals.ru](modules/literals.ru.md)
802. [pagination](modules/pagination.md)
803. [plan.ru](modules/plan.ru.md)
804. [planSchedule](modules/planSchedule.md)
805. [planWork](modules/planWork.md)
806. [planningInputMessages](modules/planningInputMessages.md)
807. [surfaces.ru](modules/surfaces.ru.md)
808. [teamwork.en](modules/teamwork.en.md)
809. [teamwork.ru](modules/teamwork.ru.md)
810. [timeEntries](modules/timeEntries.md)
811. [resources.en](modules/resources.en.md)
812. [agentDispatch.test](modules/agentDispatch.test.md)
813. [englishNames.test](modules/englishNames.test.md)
814. [i18n](modules/i18n.md)
815. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
816. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
817. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
818. [triageUtils](modules/triageUtils.md)
819. [StatusPill](modules/StatusPill.md)
820. [TriageToolbar](modules/TriageToolbar.md)
821. [dateLocale](modules/dateLocale.md)
822. [InteractiveCalendar](modules/InteractiveCalendar.md)
823. [formatsAndWording.test](modules/formatsAndWording.test.md)
824. [planWork.test](modules/planWork.test.md)
825. [resources.ru](modules/resources.ru.md)
826. [directoryModel.test](modules/directoryModel.test.md)
827. [i18n.test](modules/i18n.test.md)
828. [russianNames.test](modules/russianNames.test.md)
829. [schedulingDisplay](modules/schedulingDisplay.md)
830. [seedDisplay](modules/seedDisplay.md)
831. [SavedViewsControl](modules/SavedViewsControl.md)
832. [seedDisplay.test](modules/seedDisplay.test.md)
833. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
834. [destinations](modules/destinations.md)
835. [legacyPaths](modules/legacyPaths.md)
836. [LegacyRedirect](modules/LegacyRedirect.md)
837. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
838. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
839. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
840. [routeModules](modules/routeModules.md)
841. [DocumentMetadata](modules/DocumentMetadata.md)
842. [destinations.test](modules/destinations.test.md)
843. [helpContexts](modules/helpContexts.md)
844. [helpContexts.test](modules/helpContexts.test.md)
845. [scopeParams](modules/scopeParams.md)
846. [namedIteration](modules/namedIteration.md)
847. [namedIteration.test](modules/namedIteration.test.md)
848. [workScope](modules/workScope.md)
849. [useScopeLink](modules/useScopeLink.md)
850. [UndispatchableAgentRows](modules/UndispatchableAgentRows.md)
851. [Breadcrumbs](modules/Breadcrumbs.md)
852. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
853. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
854. [PlanReturnBar](modules/PlanReturnBar.md)
855. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
856. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
857. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
858. [SetupReturnBar](modules/SetupReturnBar.md)
859. [useScopeLink.test](modules/useScopeLink.test.md)
860. [workScope.test](modules/workScope.test.md)
861. [scopeParams.check.test](modules/scopeParams.check.test.md)
862. [workspaces](modules/workspaces.md)
863. [workspaces.test](modules/workspaces.test.md)
864. [LandingPage](modules/LandingPage.md)
865. [NotFoundPage](modules/NotFoundPage.md)
866. [healthService](modules/healthService.md)
867. [SystemHealthPanel](modules/SystemHealthPanel.md)
868. [stepUp](modules/stepUp.md)
869. [iterationStore](modules/iterationStore.md)
870. [iterationStore.test](modules/iterationStore.test.md)
871. [themeStore](modules/themeStore.md)
872. [BareLayout](modules/BareLayout.md)
873. [colorRoles.test](modules/colorRoles.test.md)
874. [planning-masters.test](modules/planning-masters.test.md)
875. [accessibilityInvariants](modules/accessibilityInvariants.md)
876. [modelAwareRouting](modules/modelAwareRouting.md)
877. [taskDetail](modules/taskDetail.md)
878. [identityFixtures](modules/identityFixtures.md)
879. [adminSession](modules/adminSession.md)
880. [lintRules.test](modules/lintRules.test.md)
881. [pageChrome](modules/pageChrome.md)
882. [renderWithProviders](modules/renderWithProviders.md)
883. [AdminViewIndicator.test](modules/AdminViewIndicator.test.md)
884. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
885. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
886. [BareLayout.test](modules/BareLayout.test.md)
887. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
888. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
889. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
890. [SettingsUnsavedBar.test](modules/SettingsUnsavedBar.test.md)
891. [FilterBar.test](modules/FilterBar.test.md)
892. [OverflowMenu.test](modules/OverflowMenu.test.md)
893. [PageLayout.test](modules/PageLayout.test.md)
894. [ViewSwitch.test](modules/ViewSwitch.test.md)
895. [LandingPage.test](modules/LandingPage.test.md)
896. [renderWithProviders.test](modules/renderWithProviders.test.md)
897. [routeRegistry](modules/routeRegistry.md)
898. [setup](modules/setup.md)
899. [types_agent](modules/types_agent.md)
900. [analyticsScope](modules/analyticsScope.md)
901. [types_calendar](modules/types_calendar.md)
902. [deliveryMetrics](modules/deliveryMetrics.md)
903. [emailSettings](modules/emailSettings.md)
904. [executionUsage](modules/executionUsage.md)
905. [types_gantt](modules/types_gantt.md)
906. [types_github](modules/types_github.md)
907. [types_iteration](modules/types_iteration.md)
908. [types_label](modules/types_label.md)
909. [outboundWebhook](modules/outboundWebhook.md)
910. [types_project](modules/types_project.md)
911. [quota](modules/quota.md)
912. [types_release](modules/types_release.md)
913. [requestSource](modules/requestSource.md)
914. [savedView](modules/savedView.md)
915. [schedulingRules](modules/schedulingRules.md)
916. [EffortModifierCard](modules/EffortModifierCard.md)
917. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
918. [SchedulingPassCard](modules/SchedulingPassCard.md)
919. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
920. [systemSettings](modules/systemSettings.md)
921. [types_task](modules/types_task.md)
922. [types_team](modules/types_team.md)
923. [types_template](modules/types_template.md)
924. [types_triage](modules/types_triage.md)
925. [workMetrics](modules/workMetrics.md)
926. [agentAccess](modules/agentAccess.md)
927. [useAgentAccess](modules/useAgentAccess.md)
928. [copyText](modules/copyText.md)
929. [CopyableBlock](modules/CopyableBlock.md)
930. [copyText.test](modules/copyText.test.md)
931. [focusLifecycle](modules/focusLifecycle.md)
932. [focusLifecycle.test](modules/focusLifecycle.test.md)
933. [formatDate](modules/formatDate.md)
934. [AgentAdminSessionBanner](modules/AgentAdminSessionBanner.md)
935. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
936. [ReleaseDeploymentHistory](modules/ReleaseDeploymentHistory.md)
937. [ModelCatalog](modules/ModelCatalog.md)
938. [ModelBindings](modules/ModelBindings.md)
939. [RuntimeIdentity](modules/RuntimeIdentity.md)
940. [TriageRow](modules/TriageRow.md)
941. [planEvidence](modules/planEvidence.md)
942. [graphLimitError](modules/graphLimitError.md)
943. [modelRouting](modules/modelRouting.md)
944. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
945. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
946. [modelRouting.test](modules/modelRouting.test.md)
947. [safeUrl](modules/safeUrl.md)
948. [sessionMode](modules/sessionMode.md)
949. [apiError](modules/apiError.md)
950. [QueryState](modules/QueryState.md)
951. [taskEditorContract](modules/taskEditorContract.md)
952. [TaskBriefEditor](modules/TaskBriefEditor.md)
953. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
954. [TriageDraftPreview](modules/TriageDraftPreview.md)
955. [TriageSuggestions](modules/TriageSuggestions.md)
956. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
957. [mutationFeedback.test](modules/mutationFeedback.test.md)
958. [adminAccess](modules/adminAccess.md)
959. [api](modules/api.md)
960. [identityService](modules/identityService.md)
961. [AdminKeyUsagePanel](modules/AdminKeyUsagePanel.md)
962. [AdminKeyUsagePanel.test](modules/AdminKeyUsagePanel.test.md)
963. [AdminMembersPanel](modules/AdminMembersPanel.md)
964. [AdminMembersPanel.test](modules/AdminMembersPanel.test.md)
965. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
966. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
967. [LocalAdminCodeForm](modules/LocalAdminCodeForm.md)
968. [AdminAccessPanel](modules/AdminAccessPanel.md)
969. [useAdminUnlock](modules/useAdminUnlock.md)
970. [AdminLockedSurface](modules/AdminLockedSurface.md)
971. [AdminLockedSurface.test](modules/AdminLockedSurface.test.md)
972. [AdminAccessGate](modules/AdminAccessGate.md)
973. [AgentAdminSession.test](modules/AgentAdminSession.test.md)
974. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
975. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
976. [StepUpPrompt](modules/StepUpPrompt.md)
977. [StepUpPrompt.test](modules/StepUpPrompt.test.md)
978. [NativeConnectionPage](modules/NativeConnectionPage.md)
979. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
980. [agentService](modules/agentService.md)
981. [ConnectionSteps](modules/ConnectionSteps.md)
982. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
983. [IdentityChangeRemedy](modules/IdentityChangeRemedy.md)
984. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
985. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
986. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
987. [useWaitingAgents](modules/useWaitingAgents.md)
988. [agentService.refusal.test](modules/agentService.refusal.test.md)
989. [agentService.test](modules/agentService.test.md)
990. [api.stepUp.test](modules/api.stepUp.test.md)
991. [deliveryMetricsService](modules/deliveryMetricsService.md)
992. [discussionService](modules/discussionService.md)
993. [TaskDiscussion](modules/TaskDiscussion.md)
994. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
995. [emailSettingsService](modules/emailSettingsService.md)
996. [executionUsageService](modules/executionUsageService.md)
997. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
998. [ganttService](modules/ganttService.md)
999. [githubService](modules/githubService.md)
1000. [labelService](modules/labelService.md)
1001. [LabelSelector](modules/LabelSelector.md)
1002. [outboundWebhookService](modules/outboundWebhookService.md)
1003. [planShareService](modules/planShareService.md)
1004. [PlanShareSection](modules/PlanShareSection.md)
1005. [PlanShareSection.test](modules/PlanShareSection.test.md)
1006. [PlanSharePage](modules/PlanSharePage.md)
1007. [PlanSharePage.test](modules/PlanSharePage.test.md)
1008. [planningInputService](modules/planningInputService.md)
1009. [usePlanningObservation](modules/usePlanningObservation.md)
1010. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
1011. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
1012. [calendarService](modules/calendarService.md)
1013. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
1014. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
1015. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
1016. [PersonCapacity](modules/PersonCapacity.md)
1017. [PersonCapacity.test](modules/PersonCapacity.test.md)
1018. [exportService](modules/exportService.md)
1019. [IterationImportDialog](modules/IterationImportDialog.md)
1020. [iterationService](modules/iterationService.md)
1021. [CapacityIssueList](modules/CapacityIssueList.md)
1022. [CapacityIssueList.test](modules/CapacityIssueList.test.md)
1023. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
1024. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
1025. [planProgress.test](modules/planProgress.test.md)
1026. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
1027. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
1028. [useWorkScope](modules/useWorkScope.md)
1029. [useAnalyticsScope](modules/useAnalyticsScope.md)
1030. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
1031. [useWorkScope.test](modules/useWorkScope.test.md)
1032. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
1033. [IdentityProvider](modules/IdentityProvider.md)
1034. [useLiveWindow.test](modules/useLiveWindow.test.md)
1035. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
1036. [planningInputService.test](modules/planningInputService.test.md)
1037. [projectService](modules/projectService.md)
1038. [IterationForm](modules/IterationForm.md)
1039. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
1040. [IterationForm.test](modules/IterationForm.test.md)
1041. [ScopeBar](modules/ScopeBar.md)
1042. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
1043. [ScopeBar.test](modules/ScopeBar.test.md)
1044. [AddMilestoneModal](modules/AddMilestoneModal.md)
1045. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
1046. [SetDatesPopover](modules/SetDatesPopover.md)
1047. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
1048. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
1049. [CreateProjectModal](modules/CreateProjectModal.md)
1050. [FirstRunLanding](modules/FirstRunLanding.md)
1051. [useFirstRunProgress](modules/useFirstRunProgress.md)
1052. [useGetStarted](modules/useGetStarted.md)
1053. [useNextSetupAction](modules/useNextSetupAction.md)
1054. [NextStepEmptyState](modules/NextStepEmptyState.md)
1055. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
1056. [releaseService](modules/releaseService.md)
1057. [ReleaseArchiveForm](modules/ReleaseArchiveForm.md)
1058. [ReleaseMoveForm](modules/ReleaseMoveForm.md)
1059. [requestSourceService](modules/requestSourceService.md)
1060. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1061. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1062. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1063. [savedViewService](modules/savedViewService.md)
1064. [schedulingRulesService](modules/schedulingRulesService.md)
1065. [sessionService](modules/sessionService.md)
1066. [snapshotService](modules/snapshotService.md)
1067. [snapshotVersions.test](modules/snapshotVersions.test.md)
1068. [systemSettingsService](modules/systemSettingsService.md)
1069. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
1070. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
1071. [taskService](modules/taskService.md)
1072. [NotificationsPanel](modules/NotificationsPanel.md)
1073. [DeliveryDependencies](modules/DeliveryDependencies.md)
1074. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
1075. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
1076. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
1077. [ImportTasksModal](modules/ImportTasksModal.md)
1078. [MetricCount](modules/MetricCount.md)
1079. [QuickCapture](modules/QuickCapture.md)
1080. [QuickCapture.test](modules/QuickCapture.test.md)
1081. [TaskContextSummary](modules/TaskContextSummary.md)
1082. [TaskDependencySelector](modules/TaskDependencySelector.md)
1083. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1084. [TaskMergeDialog](modules/TaskMergeDialog.md)
1085. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
1086. [TaskPostponeForm](modules/TaskPostponeForm.md)
1087. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
1088. [TaskRecordAcceptance](modules/TaskRecordAcceptance.md)
1089. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
1090. [TaskReviewHistory](modules/TaskReviewHistory.md)
1091. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1092. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
1093. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
1094. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
1095. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1096. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1097. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
1098. [useAgentRowFacts](modules/useAgentRowFacts.md)
1099. [useTaskReviewer](modules/useTaskReviewer.md)
1100. [TaskReviewer](modules/TaskReviewer.md)
1101. [TriageActionModal](modules/TriageActionModal.md)
1102. [TriageList](modules/TriageList.md)
1103. [TriageList.test](modules/TriageList.test.md)
1104. [overviewBacklog](modules/overviewBacklog.md)
1105. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
1106. [teamService](modules/teamService.md)
1107. [TeamForm](modules/TeamForm.md)
1108. [TeamForm.test](modules/TeamForm.test.md)
1109. [capacityMutations](modules/capacityMutations.md)
1110. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
1111. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
1112. [VacationManager](modules/VacationManager.md)
1113. [GanttBarInputs](modules/GanttBarInputs.md)
1114. [AssigneePicker](modules/AssigneePicker.md)
1115. [useTaskRowEdits](modules/useTaskRowEdits.md)
1116. [useIterationRowData](modules/useIterationRowData.md)
1117. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
1118. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
1119. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1120. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1121. [ImportTeamModal](modules/ImportTeamModal.md)
1122. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
1123. [TeamProfileManager](modules/TeamProfileManager.md)
1124. [TeamDirectory](modules/TeamDirectory.md)
1125. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
1126. [VacationCsvImport](modules/VacationCsvImport.md)
1127. [sampleProject](modules/sampleProject.md)
1128. [SampleProjectAction](modules/SampleProjectAction.md)
1129. [LocalProfilePicker](modules/LocalProfilePicker.md)
1130. [GetStartedPanel](modules/GetStartedPanel.md)
1131. [AccountMenu](modules/AccountMenu.md)
1132. [UserSessionBadge](modules/UserSessionBadge.md)
1133. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
1134. [IdentityProvider.test](modules/IdentityProvider.test.md)
1135. [assignmentOptions](modules/assignmentOptions.md)
1136. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
1137. [PlanReviewSection](modules/PlanReviewSection.md)
1138. [templateService](modules/templateService.md)
1139. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
1140. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
1141. [timeEntryService](modules/timeEntryService.md)
1142. [useTimeEntries](modules/useTimeEntries.md)
1143. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
1144. [TimeEntriesReport](modules/TimeEntriesReport.md)
1145. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
1146. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
1147. [timeEntryService.test](modules/timeEntryService.test.md)
1148. [triageService](modules/triageService.md)
1149. [AppSidebar](modules/AppSidebar.md)
1150. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
1151. [AppSidebar.test](modules/AppSidebar.test.md)
1152. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
1153. [TriageDetailPanel](modules/TriageDetailPanel.md)
1154. [TriageConvertSource](modules/TriageConvertSource.md)
1155. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1156. [usePlanningReadiness](modules/usePlanningReadiness.md)
1157. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
1158. [planningScope.test](modules/planningScope.test.md)
1159. [workspaceApi](modules/workspaceApi.md)
1160. [pageChrome.test](modules/pageChrome.test.md)
1161. [scopedPageRender.test](modules/scopedPageRender.test.md)
1162. [apiError.routing.test](modules/apiError.routing.test.md)
1163. [protectedQueries](modules/protectedQueries.md)
1164. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1165. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1166. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1167. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1168. [AgentAccessPanel](modules/AgentAccessPanel.md)
1169. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1170. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1171. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1172. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1173. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1174. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1175. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1176. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1177. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1178. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1179. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1180. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1181. [usePipeline](modules/usePipeline.md)
1182. [AgentModelAdministration](modules/AgentModelAdministration.md)
1183. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1184. [TeamPage](modules/TeamPage.md)
1185. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1186. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1187. [TeamPage.test](modules/TeamPage.test.md)
1188. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1189. [routingCheck](modules/routingCheck.md)
1190. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1191. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1192. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1193. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1194. [TaskReassign](modules/TaskReassign.md)
1195. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1196. [TaskSelectionBar](modules/TaskSelectionBar.md)
1197. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1198. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1199. [ContextHelp](modules/ContextHelp.md)
1200. [AppTopNav](modules/AppTopNav.md)
1201. [AppTopNav.test](modules/AppTopNav.test.md)
1202. [ContextHelp.test](modules/ContextHelp.test.md)
1203. [shellViewport.test](modules/shellViewport.test.md)
1204. [AccountMenu.test](modules/AccountMenu.test.md)
1205. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1206. [SettingsPage](modules/SettingsPage.md)
1207. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1208. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1209. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1210. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1211. [taskFilterDefaults](modules/taskFilterDefaults.md)
1212. [TaskFiltersBar](modules/TaskFiltersBar.md)
1213. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1214. [taskViewParams](modules/taskViewParams.md)
1215. [taskViewParams.test](modules/taskViewParams.test.md)
1216. [taskViewState](modules/taskViewState.md)
1217. [savedViewState](modules/savedViewState.md)
1218. [useSavedViewManager](modules/useSavedViewManager.md)
1219. [savedViewState.test](modules/savedViewState.test.md)
1220. [taskFilters](modules/taskFilters.md)
1221. [taskFilters.test](modules/taskFilters.test.md)
1222. [taskState](modules/taskState.md)
1223. [ReleaseForm](modules/ReleaseForm.md)
1224. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1225. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1226. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1227. [StatusChangeControl](modules/StatusChangeControl.md)
1228. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1229. [TaskWorkPanel](modules/TaskWorkPanel.md)
1230. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1231. [TaskPostponement.test](modules/TaskPostponement.test.md)
1232. [TaskReadView](modules/TaskReadView.md)
1233. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1234. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1235. [TaskReadView.drafts.test](modules/TaskReadView.drafts.test.md)
1236. [TaskReadView.test](modules/TaskReadView.test.md)
1237. [TaskReassign.test](modules/TaskReassign.test.md)
1238. [TaskRecordAcceptance.test](modules/TaskRecordAcceptance.test.md)
1239. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1240. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1241. [taskSearchResults](modules/taskSearchResults.md)
1242. [CommandMenu](modules/CommandMenu.md)
1243. [AppShell](modules/AppShell.md)
1244. [App](modules/App.md)
1245. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1246. [AppShell.test](modules/AppShell.test.md)
1247. [CommandMenu.test](modules/CommandMenu.test.md)
1248. [taskStateChip](modules/taskStateChip.md)
1249. [PlanAgentDefinitionSection](modules/PlanAgentDefinitionSection.md)
1250. [DefinitionReasonsChip](modules/DefinitionReasonsChip.md)
1251. [taskRowParts](modules/taskRowParts.md)
1252. [DefinitionReasonsChip.test](modules/DefinitionReasonsChip.test.md)
1253. [KanbanCard](modules/KanbanCard.md)
1254. [KanbanColumn](modules/KanbanColumn.md)
1255. [KanbanColumn.test](modules/KanbanColumn.test.md)
1256. [TaskRow](modules/TaskRow.md)
1257. [StoppedWork.test](modules/StoppedWork.test.md)
1258. [TaskRow.test](modules/TaskRow.test.md)
1259. [src_main](modules/src_main.md)
1260. [SettingsPage.test](modules/SettingsPage.test.md)
1261. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1262. [teamMemberLabels](modules/teamMemberLabels.md)
1263. [InitiativeForm](modules/InitiativeForm.md)
1264. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1265. [RoadmapView](modules/RoadmapView.md)
1266. [RoadmapView.test](modules/RoadmapView.test.md)
1267. [sampleProject.test](modules/sampleProject.test.md)
1268. [templateDefaults](modules/templateDefaults.md)
1269. [ProjectForm](modules/ProjectForm.md)
1270. [ProjectForm.test](modules/ProjectForm.test.md)
1271. [TaskForm](modules/TaskForm.md)
1272. [AssigneePicker.test](modules/AssigneePicker.test.md)
1273. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1274. [BacklogPanel](modules/BacklogPanel.md)
1275. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1276. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1277. [TaskEditDrawer](modules/TaskEditDrawer.md)
1278. [GanttChart](modules/GanttChart.md)
1279. [GanttChart.test](modules/GanttChart.test.md)
1280. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1281. [ProjectTaskTree](modules/ProjectTaskTree.md)
1282. [ProjectTasksTab](modules/ProjectTasksTab.md)
1283. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1284. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1285. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1286. [TaskForm.focusField.test](modules/TaskForm.focusField.test.md)
1287. [TaskForm.test](modules/TaskForm.test.md)
1288. [TaskFormSections.test](modules/TaskFormSections.test.md)
1289. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1290. [GanttPage](modules/GanttPage.md)
1291. [GanttPage.test](modules/GanttPage.test.md)
1292. [MyWorkPage](modules/MyWorkPage.md)
1293. [MyWorkPage.test](modules/MyWorkPage.test.md)
1294. [TriagePage](modules/TriagePage.md)
1295. [TriagePage.test](modules/TriagePage.test.md)
1296. [ganttChrome.test](modules/ganttChrome.test.md)
1297. [visibleWork](modules/visibleWork.md)
1298. [KanbanBoard](modules/KanbanBoard.md)
1299. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1300. [KanbanBoard.test](modules/KanbanBoard.test.md)
1301. [TaskList](modules/TaskList.md)
1302. [TaskList.test](modules/TaskList.test.md)
1303. [overviewSignals](modules/overviewSignals.md)
1304. [PipelineView](modules/PipelineView.md)
1305. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1306. [overviewSignals.test](modules/overviewSignals.test.md)
1307. [TasksPage](modules/TasksPage.md)
1308. [backlogScope.test](modules/backlogScope.test.md)
1309. [TasksPage.board.test](modules/TasksPage.board.test.md)
1310. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1311. [TasksPage.test](modules/TasksPage.test.md)
1312. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1313. [visibleWork.test](modules/visibleWork.test.md)
1314. [workNumbers](modules/workNumbers.md)
1315. [OnTrackSummary](modules/OnTrackSummary.md)
1316. [StatusDistribution](modules/StatusDistribution.md)
1317. [IterationOutlook.test](modules/IterationOutlook.test.md)
1318. [QuotaTargetEditor](modules/QuotaTargetEditor.md)
1319. [CapacityTable](modules/CapacityTable.md)
1320. [QuotaUtilizationPanel](modules/QuotaUtilizationPanel.md)
1321. [TeamList](modules/TeamList.md)
1322. [CapacitySection](modules/CapacitySection.md)
1323. [CapacitySection.test](modules/CapacitySection.test.md)
1324. [QuotaCapacity.test](modules/QuotaCapacity.test.md)
1325. [IterationCapacityLine](modules/IterationCapacityLine.md)
1326. [TeamList.test](modules/TeamList.test.md)
1327. [IterationList](modules/IterationList.md)
1328. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1329. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1330. [PlanBlockersSection](modules/PlanBlockersSection.md)
1331. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1332. [PlanScheduleSection](modules/PlanScheduleSection.md)
1333. [PlanWorkSection](modules/PlanWorkSection.md)
1334. [projectDetailShared](modules/projectDetailShared.md)
1335. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1336. [MilestonesSection](modules/MilestonesSection.md)
1337. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1338. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1339. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1340. [ProjectReleasesTab.test](modules/ProjectReleasesTab.test.md)
1341. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1342. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1343. [WorkMetricsLine](modules/WorkMetricsLine.md)
1344. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1345. [MetricCount.test](modules/MetricCount.test.md)
1346. [planningLinks.test](modules/planningLinks.test.md)
1347. [AnalyticsPage](modules/AnalyticsPage.md)
1348. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1349. [scopedPages.test](modules/scopedPages.test.md)
1350. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1351. [OverviewPage](modules/OverviewPage.md)
1352. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1353. [OverviewPage.test](modules/OverviewPage.test.md)
1354. [PlanPage](modules/PlanPage.md)
1355. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1356. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1357. [PlanIterations.test](modules/PlanIterations.test.md)
1358. [PlanPage.test](modules/PlanPage.test.md)
1359. [ProjectDetailPage](modules/ProjectDetailPage.md)
1360. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1361. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1362. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1363. [ProjectsPage](modules/ProjectsPage.md)
1364. [ProjectsPage.test](modules/ProjectsPage.test.md)
1365. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1366. [vite.config](modules/vite.config.md)
1367. [vitest.config](modules/vitest.config.md)
1368. [create_agent_actor](modules/create_agent_actor.md)
1369. [generate_workchord_keys](modules/generate_workchord_keys.md)
1370. [setup_agent_team](modules/setup_agent_team.md)
1371. [build_agent_skills](modules/build_agent_skills.md)
1372. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1373. [android_qualification](modules/android_qualification.md)
1374. [android_web_peer](modules/android_web_peer.md)
1375. [apt_runtime](modules/apt_runtime.md)
1376. [browser_performance](modules/browser_performance.md)
1377. [browser_planning_inputs](modules/browser_planning_inputs.md)
1378. [browser_worker](modules/browser_worker.md)
1379. [browser_managed_work](modules/browser_managed_work.md)
1380. [browser_write_readback](modules/browser_write_readback.md)
1381. [check_markdown_links](modules/check_markdown_links.md)
1382. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1383. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1384. [ci_runtime](modules/ci_runtime.md)
1385. [classify_change_scope](modules/classify_change_scope.md)
1386. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1387. [postgres_runtime](modules/postgres_runtime.md)
1388. [qualify_iteration_job](modules/qualify_iteration_job.md)
1389. [run_android_checks](modules/run_android_checks.md)
1390. [run_disposable_checks](modules/run_disposable_checks.md)
1391. [select_backend_tests](modules/select_backend_tests.md)
1392. [serve_disposable_api](modules/serve_disposable_api.md)
1393. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1394. [test_apt_runtime](modules/test_apt_runtime.md)
1395. [test_check_markdown_links](modules/test_check_markdown_links.md)
1396. [test_ci_runtime](modules/test_ci_runtime.md)
1397. [test_classify_change_scope](modules/test_classify_change_scope.md)
1398. [test_database_shards](modules/test_database_shards.md)
1399. [test_native_runtimes](modules/test_native_runtimes.md)
1400. [test_select_backend_tests](modules/test_select_backend_tests.md)
1401. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1402. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1403. [start_demo_workspace](modules/start_demo_workspace.md)
1404. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1405. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1406. [generate_client_contract](modules/generate_client_contract.md)
1407. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1408. [load_common](modules/load_common.md)
1409. [collect](modules/collect.md)
1410. [result](modules/result.md)
1411. [compare](modules/compare.md)
1412. [finalize](modules/finalize.md)
1413. [qualify](modules/qualify.md)
1414. [resilience](modules/resilience.md)
1415. [run](modules/run.md)
1416. [seal](modules/seal.md)
1417. [seed](modules/seed.md)
1418. [source_binding](modules/source_binding.md)
1419. [local_baseline](modules/local_baseline.md)
1420. [service_worksets](modules/service_worksets.md)
1421. [explorer_cards](modules/explorer_cards.md)
1422. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1423. [isolated_rehearsal](modules/isolated_rehearsal.md)
1424. [record_release_deployment](modules/record_release_deployment.md)
1425. [seed_adoption_env](modules/seed_adoption_env.md)
1426. [write_deployment_record](modules/write_deployment_record.md)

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
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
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
| [models_supplier_quota](modules/models_supplier_quota.md) | `AMOUNT_SCALE = Decimal`, `event.listen`, `event.listen`, `SUPPLIER_QUOTA_TABLES = frozenset` |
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
| [supplier_accounts](modules/supplier_accounts.md) | `router = APIRouter`, `Admin = Depends` |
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
| [schemas_release](modules/schemas_release.md) | `DEPLOYMENT_CLOCK_SKEW = timedelta` |
| [schemas_supplier_quota](modules/schemas_supplier_quota.md) | `SupplierAccountResponse.model_rebuild`, `SupplierMeasurementResponse.model_rebuild` |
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
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger`, `SUPPLIER_QUOTA_ISSUE_CODES = frozenset` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [plan_checkpoints](modules/plan_checkpoints.md) | `REPORTED_TEAM_CODES = frozenset` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
| [project_github_repository_service](modules/project_github_repository_service.md) | `_REPOSITORY = re.compile` |
| [quota_planning](modules/quota_planning.md) | `ADVISORY_ISSUE_CODES = frozenset`, `HUNDRED = Decimal`, `EPSILON = Decimal`, `NOON = time` |
| [routing_calibration_contract_service](modules/routing_calibration_contract_service.md) | `_REVIEW_CLOCK_SKEW = timedelta` |
| [scheduler_service](modules/scheduler_service.md) | `logger = logging.getLogger` |
| [scheduling_rules_service](modules/scheduling_rules_service.md) | `logger = logging.getLogger`, `CONDITION_PATTERN = re.compile` |
| [session_service](modules/session_service.md) | `_SESSION_TOKEN_PATTERN = re.compile` |
| [snapshot_service](modules/snapshot_service.md) | `SNAPSHOTS_DIR = Path`, `SNAPSHOT_REASON_PATTERN = re.compile`, `SNAPSHOT_FILENAME_PATTERN = re.compile` |
| [supplier_capacity_service](modules/supplier_capacity_service.md) | `MAX_EXPECTED_HOURS = Decimal`, `MIN_SAMPLE_HOURS = Decimal`, `HOUR = Decimal` |
| [supplier_quota_service](modules/supplier_quota_service.md) | `WEEK = timedelta`, `STALE_AFTER = timedelta`, `EARLY_RESET = timedelta`, `MAX_RESET_AHEAD = timedelta`, `MAX_SESSION_LIMIT_AHEAD = timedelta`, `CLOCK_SKEW = timedelta`, `HUNDRED = Decimal`, `ZERO = Decimal` |
| [supplier_run_service](modules/supplier_run_service.md) | `MEASUREMENT_GRACE = timedelta`, `REPORT_WAIT = timedelta`, `MIN_SAMPLE_HOURS = Decimal`, `MAX_CHARGE = Decimal`, `MILLION = Decimal`, `CACHE_WRITE_FACTOR = Decimal`, `RECENT_FLAGS = timedelta` |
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
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_quota_planning](modules/test_quota_planning.md) | `NOW = datetime`, `RESETS = datetime`, `WORKER_SCOPES = json.dumps` |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | `CODE_SHAPE = re.compile` |
| [test_release_disconnected_work](modules/test_release_disconnected_work.md) | `pytestmark = pytest.mark.usefixtures`, `STALE = timedelta` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
| [test_runner_lifecycle](modules/test_runner_lifecycle.md) | `example = _load_example`, `SUPPORTED = list`, `OLDER = sorted` |
| [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md) | `TODAY = date`, `NOW = datetime.fromisoformat` |
| [test_supplier_capacity](modules/test_supplier_capacity.md) | `H = timedelta`, `MIGRATION = importlib.import_module` |
| [test_supplier_cost_limits](modules/test_supplier_cost_limits.md) | `MIGRATION = importlib.import_module` |
| [test_supplier_quota](modules/test_supplier_quota.md) | `NOW = datetime.fromisoformat`, `RESETS = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
| [test_supplier_run_charges](modules/test_supplier_run_charges.md) | `NOW = datetime.fromisoformat`, `MIGRATION = importlib.import_module` |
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
| [QuotaCapacity.test](modules/QuotaCapacity.test.md) | `team = hoisted`, `mock`, `iterations = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |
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
| `create_supplier_account` | factory | [supplier_accounts](modules/supplier_accounts.md) |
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
