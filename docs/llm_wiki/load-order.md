# Load order

Topological module load / startup order and import-time side effects.

## Load order

<!-- Dependency-first order: each module loads after the internal modules it imports. -->

TypeScript binding imports are possible startup constraints: their emission depends on compiler settings. Guaranteed-erased type imports are excluded. This is a static projection, not an emitted-JavaScript execution trace.

1. [agent_contract](modules/agent_contract.md)
2. [agent_key_file](modules/agent_key_file.md)
3. [autonomy_canonical](modules/autonomy_canonical.md)
4. [autonomy___init__](modules/autonomy___init__.md)
5. [loader](modules/loader.md)
6. [postgresql___init__](modules/postgresql___init__.md)
7. [topology](modules/topology.md)
8. [execution_mode](modules/execution_mode.md)
9. [signing](modules/signing.md)
10. [charter](modules/charter.md)
11. [contracts___init__](modules/contracts___init__.md)
12. [evidence](modules/evidence.md)
13. [leases](modules/leases.md)
14. [orchestration](modules/orchestration.md)
15. [preflight](modules/preflight.md)
16. [providers](modules/providers.md)
17. [status](modules/status.md)
18. [handoff](modules/handoff.md)
19. [build_identity](modules/build_identity.md)
20. [autonomy_server_acceptance](modules/autonomy_server_acceptance.md)
21. [acceptance_artifacts](modules/acceptance_artifacts.md)
22. [ci_scope](modules/ci_scope.md)
23. [agent_preflight](modules/agent_preflight.md)
24. [iteration_ci_jobs](modules/iteration_ci_jobs.md)
25. [iteration_ci](modules/iteration_ci.md)
26. [iteration_hook_process](modules/iteration_hook_process.md)
27. [iteration_profiles](modules/iteration_profiles.md)
28. [iteration_hooks](modules/iteration_hooks.md)
29. [cli_server_acceptance](modules/cli_server_acceptance.md)
30. [commands](modules/commands.md)
31. [database_config](modules/database_config.md)
32. [config](modules/config.md)
33. [authority](modules/authority.md)
34. [database_migration_manifest](modules/database_migration_manifest.md)
35. [database_migration_cutover](modules/database_migration_cutover.md)
36. [cli_cutover](modules/cli_cutover.md)
37. [database_migration_closeout](modules/database_migration_closeout.md)
38. [cli_closeout](modules/cli_closeout.md)
39. [project_identity](modules/project_identity.md)
40. [allocation_identity](modules/allocation_identity.md)
41. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
42. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
43. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
44. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
45. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
46. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
47. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
48. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
49. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
50. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
51. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
52. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
53. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
54. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
55. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
56. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
57. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
58. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
59. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
60. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
61. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
62. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
63. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
64. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
65. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
66. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
67. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
68. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
69. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
70. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
71. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
72. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
73. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
74. [20261128_0035_github_merge_rule_scope](modules/20261128_0035_github_merge_rule_scope.md)
75. [query_limits](modules/query_limits.md)
76. [refusal_next_steps](modules/refusal_next_steps.md)
77. [runtime_telemetry](modules/runtime_telemetry.md)
78. [database_runtime](modules/database_runtime.md)
79. [app_maintenance](modules/app_maintenance.md)
80. [mutation_versions](modules/mutation_versions.md)
81. [schemas_agent_connect](modules/schemas_agent_connect.md)
82. [schemas_agent_planning](modules/schemas_agent_planning.md)
83. [agent_skill_bundle](modules/agent_skill_bundle.md)
84. [agent_team_setup](modules/agent_team_setup.md)
85. [schemas_autonomy](modules/schemas_autonomy.md)
86. [schemas_common](modules/schemas_common.md)
87. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
88. [delivery_metrics](modules/delivery_metrics.md)
89. [schemas_execution_usage](modules/schemas_execution_usage.md)
90. [import_review](modules/import_review.md)
91. [schemas_intake](modules/schemas_intake.md)
92. [schemas_label](modules/schemas_label.md)
93. [schemas_maintenance](modules/schemas_maintenance.md)
94. [manual_provenance](modules/manual_provenance.md)
95. [schemas_plan_share](modules/schemas_plan_share.md)
96. [planning_inputs](modules/planning_inputs.md)
97. [schemas_calendar](modules/schemas_calendar.md)
98. [schemas_review_evidence](modules/schemas_review_evidence.md)
99. [schemas_saved_view](modules/schemas_saved_view.md)
100. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
101. [schemas_session](modules/schemas_session.md)
102. [snapshot](modules/snapshot.md)
103. [schemas_system_settings](modules/schemas_system_settings.md)
104. [schemas_email_settings](modules/schemas_email_settings.md)
105. [schemas_task_domain](modules/schemas_task_domain.md)
106. [schemas_task_replacement](modules/schemas_task_replacement.md)
107. [task_routing](modules/task_routing.md)
108. [schemas_task_brief](modules/schemas_task_brief.md)
109. [schemas_llm](modules/schemas_llm.md)
110. [schemas_team](modules/schemas_team.md)
111. [schemas_template](modules/schemas_template.md)
112. [schemas_time_entry](modules/schemas_time_entry.md)
113. [time_report](modules/time_report.md)
114. [schemas_work_metrics](modules/schemas_work_metrics.md)
115. [schemas_iteration](modules/schemas_iteration.md)
116. [schemas_project](modules/schemas_project.md)
117. [schemas_release](modules/schemas_release.md)
118. [security](modules/security.md)
119. [server_features](modules/server_features.md)
120. [agent_routing_policy](modules/agent_routing_policy.md)
121. [agent_routing](modules/agent_routing.md)
122. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
123. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
124. [agent_routing_rollout](modules/agent_routing_rollout.md)
125. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
126. [routers_agent_connect](modules/routers_agent_connect.md)
127. [agent_team_credentials](modules/agent_team_credentials.md)
128. [bounded_scope_reads](modules/bounded_scope_reads.md)
129. [import_review_service](modules/import_review_service.md)
130. [language_service](modules/language_service.md)
131. [plan_checkpoints](modules/plan_checkpoints.md)
132. [planning_input_context](modules/planning_input_context.md)
133. [planning_issues](modules/planning_issues.md)
134. [scheduling_rules_service](modules/scheduling_rules_service.md)
135. [upgrade_service](modules/upgrade_service.md)
136. [upgrade](modules/upgrade.md)
137. [settings_read](modules/settings_read.md)
138. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
139. [sql_semantics](modules/sql_semantics.md)
140. [exceptions](modules/exceptions.md)
141. [github_links](modules/github_links.md)
142. [schemas_github](modules/schemas_github.md)
143. [text_similarity](modules/text_similarity.md)
144. [time](modules/time.md)
145. [observability](modules/observability.md)
146. [app_database](modules/app_database.md)
147. [models_autonomy](modules/models_autonomy.md)
148. [models_calendar](modules/models_calendar.md)
149. [models_capacity](modules/models_capacity.md)
150. [models_database_migration](modules/models_database_migration.md)
151. [models_delivery_dependency](modules/models_delivery_dependency.md)
152. [models_discussion](modules/models_discussion.md)
153. [models_execution_usage](modules/models_execution_usage.md)
154. [models_external_link](modules/models_external_link.md)
155. [models_github](modules/models_github.md)
156. [models_identity](modules/models_identity.md)
157. [models_iteration](modules/models_iteration.md)
158. [models_label](modules/models_label.md)
159. [models_maintenance](modules/models_maintenance.md)
160. [native_connection](modules/native_connection.md)
161. [models_outbound_webhook](modules/models_outbound_webhook.md)
162. [models_plan_share](modules/models_plan_share.md)
163. [models_release](modules/models_release.md)
164. [models_project](modules/models_project.md)
165. [models_request_source](modules/models_request_source.md)
166. [models_routing_calibration](modules/models_routing_calibration.md)
167. [models_routing_qualification](modules/models_routing_qualification.md)
168. [models_runtime_observation](modules/models_runtime_observation.md)
169. [models_saved_view](modules/models_saved_view.md)
170. [models_system_settings](modules/models_system_settings.md)
171. [models_task](modules/models_task.md)
172. [recovery](modules/recovery.md)
173. [models_task_brief](modules/models_task_brief.md)
174. [models_task_postponement](modules/models_task_postponement.md)
175. [models_task_replacement](modules/models_task_replacement.md)
176. [task_status_log](modules/task_status_log.md)
177. [team_member](modules/team_member.md)
178. [models_agent](modules/models_agent.md)
179. [delivery_observation](modules/delivery_observation.md)
180. [models_template](modules/models_template.md)
181. [models_time_entry](modules/models_time_entry.md)
182. [models_triage](modules/models_triage.md)
183. [user_session](modules/user_session.md)
184. [models___init__](modules/models___init__.md)
185. [catalog](modules/catalog.md)
186. [database_migration_canonical](modules/database_migration_canonical.md)
187. [source](modules/source.md)
188. [transfer](modules/transfer.md)
189. [cli_database_migration](modules/cli_database_migration.md)
190. [database_migration___init__](modules/database_migration___init__.md)
191. [migrations_env](modules/migrations_env.md)
192. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
193. [calendar_rules](modules/calendar_rules.md)
194. [calendar_service](modules/calendar_service.md)
195. [calendars](modules/calendars.md)
196. [capacity_adjustments](modules/capacity_adjustments.md)
197. [capacity_service](modules/capacity_service.md)
198. [routers_capacity](modules/routers_capacity.md)
199. [delivery_dependency_service](modules/delivery_dependency_service.md)
200. [delivery_metrics_service](modules/delivery_metrics_service.md)
201. [dependency_order](modules/dependency_order.md)
202. [discussion_service](modules/discussion_service.md)
203. [execution_planning_window](modules/execution_planning_window.md)
204. [allocation_removal](modules/allocation_removal.md)
205. [identity_service](modules/identity_service.md)
206. [import_planning_service](modules/import_planning_service.md)
207. [iteration_date_move](modules/iteration_date_move.md)
208. [iteration_service](modules/iteration_service.md)
209. [iterations](modules/iterations.md)
210. [label_service](modules/label_service.md)
211. [labels](modules/labels.md)
212. [manual_provenance_service](modules/manual_provenance_service.md)
213. [native_session_service](modules/native_session_service.md)
214. [saved_view_service](modules/saved_view_service.md)
215. [session_service](modules/session_service.md)
216. [http_authority](modules/http_authority.md)
217. [routers_identity](modules/routers_identity.md)
218. [saved_views](modules/saved_views.md)
219. [routers_session](modules/routers_session.md)
220. [task_brief_service](modules/task_brief_service.md)
221. [task_context_revision_service](modules/task_context_revision_service.md)
222. [task_display_state](modules/task_display_state.md)
223. [task_domain_service](modules/task_domain_service.md)
224. [task_hierarchy_service](modules/task_hierarchy_service.md)
225. [task_postponement_service](modules/task_postponement_service.md)
226. [task_reactivation_service](modules/task_reactivation_service.md)
227. [task_recovery_service](modules/task_recovery_service.md)
228. [task_replacement_service](modules/task_replacement_service.md)
229. [task_routing_service](modules/task_routing_service.md)
230. [task_timeline_service](modules/task_timeline_service.md)
231. [team_service](modules/team_service.md)
232. [routers_team](modules/routers_team.md)
233. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
234. [snapshot_service](modules/snapshot_service.md)
235. [plan_share_service](modules/plan_share_service.md)
236. [plan_shares](modules/plan_shares.md)
237. [template_service](modules/template_service.md)
238. [templates](modules/templates.md)
239. [time_entry_service](modules/time_entry_service.md)
240. [time_report_service](modules/time_report_service.md)
241. [services_work_metrics](modules/services_work_metrics.md)
242. [capacity_transfers](modules/capacity_transfers.md)
243. [import_parser](modules/import_parser.md)
244. [url_policy](modules/url_policy.md)
245. [schemas_external_link](modules/schemas_external_link.md)
246. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
247. [schemas_request_source](modules/schemas_request_source.md)
248. [review_provenance](modules/review_provenance.md)
249. [system_settings_service](modules/system_settings_service.md)
250. [routers_system_settings](modules/routers_system_settings.md)
251. [email_settings_service](modules/email_settings_service.md)
252. [routers_email_settings](modules/routers_email_settings.md)
253. [notification_service](modules/notification_service.md)
254. [outbound_webhook_service](modules/outbound_webhook_service.md)
255. [worker](modules/worker.md)
256. [outbound_webhooks](modules/outbound_webhooks.md)
257. [external_link_service](modules/external_link_service.md)
258. [github_status_service](modules/github_status_service.md)
259. [github_reconciliation_service](modules/github_reconciliation_service.md)
260. [request_source_service](modules/request_source_service.md)
261. [request_sources](modules/request_sources.md)
262. [project_service](modules/project_service.md)
263. [task_status_service](modules/task_status_service.md)
264. [source_link_policy](modules/source_link_policy.md)
265. [schemas_task](modules/schemas_task.md)
266. [schemas_gantt](modules/schemas_gantt.md)
267. [schemas_task_postponement](modules/schemas_task_postponement.md)
268. [task_detail](modules/task_detail.md)
269. [schemas_triage](modules/schemas_triage.md)
270. [schemas___init__](modules/schemas___init__.md)
271. [schemas_agent](modules/schemas_agent.md)
272. [agent_run_read](modules/agent_run_read.md)
273. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
274. [agent_readiness](modules/agent_readiness.md)
275. [llm_service](modules/llm_service.md)
276. [runtime_observation_service](modules/runtime_observation_service.md)
277. [task_detail_service](modules/task_detail_service.md)
278. [task_import_service](modules/task_import_service.md)
279. [task_service](modules/task_service.md)
280. [export](modules/export.md)
281. [snapshots](modules/snapshots.md)
282. [agent_routing_observability](modules/agent_routing_observability.md)
283. [agent_service](modules/agent_service.md)
284. [iteration_publish](modules/iteration_publish.md)
285. [iteration_dispatch](modules/iteration_dispatch.md)
286. [iteration_supervisor](modules/iteration_supervisor.md)
287. [agent_skill_bundles](modules/agent_skill_bundles.md)
288. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
289. [agent_routing_service](modules/agent_routing_service.md)
290. [agent_team_setup_service](modules/agent_team_setup_service.md)
291. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
292. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
293. [execution_reconciliation](modules/execution_reconciliation.md)
294. [execution_usage_service](modules/execution_usage_service.md)
295. [routers_task_domain](modules/routers_task_domain.md)
296. [delivery_dependencies](modules/delivery_dependencies.md)
297. [routers_discussion](modules/routers_discussion.md)
298. [time_entries](modules/time_entries.md)
299. [agent_run_read_service](modules/agent_run_read_service.md)
300. [github_status_automation_service](modules/github_status_automation_service.md)
301. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
302. [maintenance_window_service](modules/maintenance_window_service.md)
303. [maintenance_windows](modules/maintenance_windows.md)
304. [release_service](modules/release_service.md)
305. [projects](modules/projects.md)
306. [services_review_evidence](modules/services_review_evidence.md)
307. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
308. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
309. [scheduler_service](modules/scheduler_service.md)
310. [routers_gantt](modules/routers_gantt.md)
311. [routers_llm](modules/routers_llm.md)
312. [agent_planning_service](modules/agent_planning_service.md)
313. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
314. [retained_planning_output](modules/retained_planning_output.md)
315. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
316. [tasks](modules/tasks.md)
317. [triage_service](modules/triage_service.md)
318. [routers_triage](modules/routers_triage.md)
319. [agent_work_service](modules/agent_work_service.md)
320. [mcp_agent_tools](modules/mcp_agent_tools.md)
321. [mcp_server](modules/mcp_server.md)
322. [routers_agent](modules/routers_agent.md)
323. [routers_agent_planning](modules/routers_agent_planning.md)
324. [agent_catalog](modules/agent_catalog.md)
325. [github_webhook_service](modules/github_webhook_service.md)
326. [routers_github](modules/routers_github.md)
327. [web_intake_service](modules/web_intake_service.md)
328. [routers_intake](modules/routers_intake.md)
329. [app_main](modules/app_main.md)
330. [routers___init__](modules/routers___init__.md)
331. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
332. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
333. [test_server_acceptance](modules/test_server_acceptance.md)
334. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
335. [test_work_package_service](modules/test_work_package_service.md)
336. [test_database_configuration](modules/test_database_configuration.md)
337. [test_deployment_topology](modules/test_deployment_topology.md)
338. [test_observability](modules/test_observability.md)
339. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
340. [test_query_boundaries](modules/test_query_boundaries.md)
341. [test_runtime_policy](modules/test_runtime_policy.md)
342. [test_schema_behavior](modules/test_schema_behavior.md)
343. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
344. [test_cutover_evidence](modules/test_cutover_evidence.md)
345. [test_documentation_boundary](modules/test_documentation_boundary.md)
346. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
347. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
348. [test_source_preflight](modules/test_source_preflight.md)
349. [test_transfer_catalog](modules/test_transfer_catalog.md)
350. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
351. [0001_wave0_probe](modules/0001_wave0_probe.md)
352. [test_allocation_identity](modules/test_allocation_identity.md)
353. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
354. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
355. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
356. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
357. [test_initial_schema](modules/test_initial_schema.md)
358. [test_profile_identity](modules/test_profile_identity.md)
359. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
360. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
361. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
362. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
363. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
364. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
365. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
366. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
367. [test_android_cleanup](modules/test_android_cleanup.md)
368. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
369. [test_load_tooling](modules/test_load_tooling.md)
370. [test_local_baseline](modules/test_local_baseline.md)
371. [test_routing_evidence](modules/test_routing_evidence.md)
372. [support_database](modules/support_database.md)
373. [database_shards](modules/database_shards.md)
374. [delivery](modules/delivery.md)
375. [factories](modules/factories.md)
376. [faults](modules/faults.md)
377. [iteration_cli_child](modules/iteration_cli_child.md)
378. [runtime_peer](modules/runtime_peer.md)
379. [schema](modules/schema.md)
380. [support___init__](modules/support___init__.md)
381. [conftest](modules/conftest.md)
382. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
383. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
384. [test_project_identity](modules/test_project_identity.md)
385. [test_project_identity_scope](modules/test_project_identity_scope.md)
386. [test_populated_history_migration](modules/test_populated_history_migration.md)
387. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
388. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
389. [transactions](modules/transactions.md)
390. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
391. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
392. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
393. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
394. [test_agent_routing_data](modules/test_agent_routing_data.md)
395. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
396. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
397. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
398. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
399. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
400. [test_agent_routing_service](modules/test_agent_routing_service.md)
401. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
402. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
403. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
404. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
405. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
406. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
407. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
408. [test_authority_migrations](modules/test_authority_migrations.md)
409. [test_capacity_contract](modules/test_capacity_contract.md)
410. [test_client_contract](modules/test_client_contract.md)
411. [test_database_harness](modules/test_database_harness.md)
412. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
413. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
414. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
415. [test_agent_team_setup](modules/test_agent_team_setup.md)
416. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
417. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
418. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
419. [test_analytics_scopes](modules/test_analytics_scopes.md)
420. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
421. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
422. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
423. [test_deployment_configuration](modules/test_deployment_configuration.md)
424. [test_deployment_record](modules/test_deployment_record.md)
425. [test_effective_deferral](modules/test_effective_deferral.md)
426. [test_execution_usage](modules/test_execution_usage.md)
427. [test_execution_working_dates](modules/test_execution_working_dates.md)
428. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
429. [test_github_reconciliation](modules/test_github_reconciliation.md)
430. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
431. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
432. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
433. [test_intake_source_link](modules/test_intake_source_link.md)
434. [test_iteration_hooks](modules/test_iteration_hooks.md)
435. [test_iteration_profiles](modules/test_iteration_profiles.md)
436. [test_iteration_publish](modules/test_iteration_publish.md)
437. [test_iteration_supervisor](modules/test_iteration_supervisor.md)
438. [test_managed_authority](modules/test_managed_authority.md)
439. [test_allocation_recovery](modules/test_allocation_recovery.md)
440. [test_assignment_paging](modules/test_assignment_paging.md)
441. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
442. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
443. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
444. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
445. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
446. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
447. [test_metric_matches](modules/test_metric_matches.md)
448. [test_mobile_contract](modules/test_mobile_contract.md)
449. [test_mutation_versions](modules/test_mutation_versions.md)
450. [test_native_connections](modules/test_native_connections.md)
451. [test_observer_sessions](modules/test_observer_sessions.md)
452. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
453. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
454. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
455. [test_person_run_reads](modules/test_person_run_reads.md)
456. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
457. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
458. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
459. [test_plan_shares](modules/test_plan_shares.md)
460. [test_planning_input_context](modules/test_planning_input_context.md)
461. [test_planning_issues](modules/test_planning_issues.md)
462. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
463. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
464. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
465. [test_process_roles](modules/test_process_roles.md)
466. [test_profile_capacity](modules/test_profile_capacity.md)
467. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
468. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
469. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
470. [test_project_review_policy](modules/test_project_review_policy.md)
471. [test_project_working_timezone](modules/test_project_working_timezone.md)
472. [test_readiness_detail](modules/test_readiness_detail.md)
473. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
474. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
475. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
476. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
477. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
478. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
479. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
480. [test_runtime_observations](modules/test_runtime_observations.md)
481. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
482. [test_saved_view_service](modules/test_saved_view_service.md)
483. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
484. [test_iteration_dispatch](modules/test_iteration_dispatch.md)
485. [test_maintenance_window](modules/test_maintenance_window.md)
486. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
487. [test_schedule_working_date](modules/test_schedule_working_date.md)
488. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
489. [test_server_features](modules/test_server_features.md)
490. [test_settings_read_access](modules/test_settings_read_access.md)
491. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
492. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
493. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
494. [test_task_domain](modules/test_task_domain.md)
495. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
496. [test_delivery_metrics](modules/test_delivery_metrics.md)
497. [test_human_work_queries](modules/test_human_work_queries.md)
498. [test_task_discussion](modules/test_task_discussion.md)
499. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
500. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
501. [test_task_pagination](modules/test_task_pagination.md)
502. [test_task_postponement](modules/test_task_postponement.md)
503. [test_planning_read_models](modules/test_planning_read_models.md)
504. [test_task_reactivation](modules/test_task_reactivation.md)
505. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
506. [test_task_supersession](modules/test_task_supersession.md)
507. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
508. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
509. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
510. [test_review_provenance](modules/test_review_provenance.md)
511. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
512. [test_capacity_transfers](modules/test_capacity_transfers.md)
513. [test_current_workload_transport](modules/test_current_workload_transport.md)
514. [test_iteration_date_move](modules/test_iteration_date_move.md)
515. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
516. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
517. [test_routing_preview_size](modules/test_routing_preview_size.md)
518. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
519. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
520. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
521. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
522. [test_execution_planning_window](modules/test_execution_planning_window.md)
523. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
524. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
525. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
526. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
527. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
528. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
529. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
530. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
531. [test_task_replacement](modules/test_task_replacement.md)
532. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
533. [test_team_topology_read](modules/test_team_topology_read.md)
534. [test_terminal_task_states](modules/test_terminal_task_states.md)
535. [test_time_entries](modules/test_time_entries.md)
536. [test_time_reports](modules/test_time_reports.md)
537. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
538. [test_unused_allocation](modules/test_unused_allocation.md)
539. [test_verification_preview_history](modules/test_verification_preview_history.md)
540. [test_verifier_presence](modules/test_verifier_presence.md)
541. [test_work_correctness](modules/test_work_correctness.md)
542. [test_work_delivery_links](modules/test_work_delivery_links.md)
543. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
544. [single-page-toolbar](modules/single-page-toolbar.md)
545. [eslint.config](modules/eslint.config.md)
546. [check-bundle-budget](modules/check-bundle-budget.md)
547. [check-query-feedback](modules/check-query-feedback.md)
548. [check-tailwind-classes](modules/check-tailwind-classes.md)
549. [check-task-selection-layout](modules/check-task-selection-layout.md)
550. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
551. [find-unused-exports](modules/find-unused-exports.md)
552. [Checkbox](modules/Checkbox.md)
553. [CollapsibleSection](modules/CollapsibleSection.md)
554. [DisabledReason](modules/DisabledReason.md)
555. [Input](modules/Input.md)
556. [Input.test](modules/Input.test.md)
557. [Select](modules/Select.md)
558. [Textarea](modules/Textarea.md)
559. [buttonStyles](modules/buttonStyles.md)
560. [Button](modules/Button.md)
561. [Button.test](modules/Button.test.md)
562. [ButtonLink](modules/ButtonLink.md)
563. [ButtonLink.test](modules/ButtonLink.test.md)
564. [dialogLayer](modules/dialogLayer.md)
565. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
566. [Modal](modules/Modal.md)
567. [ConfirmDialog](modules/ConfirmDialog.md)
568. [formControlLabels.test](modules/formControlLabels.test.md)
569. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
570. [leaveGuardBypass](modules/leaveGuardBypass.md)
571. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
572. [useConfirmDialog](modules/useConfirmDialog.md)
573. [LiveWindowStatus](modules/LiveWindowStatus.md)
574. [WorkFreshness](modules/WorkFreshness.md)
575. [toast](modules/toast.md)
576. [ToastProvider](modules/ToastProvider.md)
577. [ToastProvider.test](modules/ToastProvider.test.md)
578. [unscheduledReason](modules/unscheduledReason.md)
579. [UnscheduledTasks](modules/UnscheduledTasks.md)
580. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
581. [LabelChip](modules/LabelChip.md)
582. [BrandMark](modules/BrandMark.md)
583. [ScopePicker](modules/ScopePicker.md)
584. [commandMenuEvents](modules/commandMenuEvents.md)
585. [setupGuideEvents](modules/setupGuideEvents.md)
586. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
587. [projectPortfolio](modules/projectPortfolio.md)
588. [AccessKeysSummary](modules/AccessKeysSummary.md)
589. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
590. [ConstraintsPanel](modules/ConstraintsPanel.md)
591. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
592. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
593. [WithheldValuesNote](modules/WithheldValuesNote.md)
594. [protectedQueryKeys](modules/protectedQueryKeys.md)
595. [settingsFieldLabels](modules/settingsFieldLabels.md)
596. [sharedUnlock](modules/sharedUnlock.md)
597. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
598. [AssigneeSelect](modules/AssigneeSelect.md)
599. [claimTime](modules/claimTime.md)
600. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
601. [SortableTaskItem](modules/SortableTaskItem.md)
602. [TaskCreateSections](modules/TaskCreateSections.md)
603. [TaskViewOptions](modules/TaskViewOptions.md)
604. [taskDraftStorage](modules/taskDraftStorage.md)
605. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
606. [taskRowValues](modules/taskRowValues.md)
607. [taskViewSession](modules/taskViewSession.md)
608. [useDraftDismissal](modules/useDraftDismissal.md)
609. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
610. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
611. [useTaskSelection](modules/useTaskSelection.md)
612. [ModelBindings](modules/ModelBindings.md)
613. [directoryModel](modules/directoryModel.md)
614. [directoryModel.test](modules/directoryModel.test.md)
615. [FilterBar](modules/FilterBar.md)
616. [InlineEmptyState](modules/InlineEmptyState.md)
617. [MasterProgress](modules/MasterProgress.md)
618. [MasterProgress.test](modules/MasterProgress.test.md)
619. [OverflowMenu](modules/OverflowMenu.md)
620. [PageLayout](modules/PageLayout.md)
621. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
622. [PageToolbar](modules/PageToolbar.md)
623. [PageToolbar.test](modules/PageToolbar.test.md)
624. [SectionCard](modules/SectionCard.md)
625. [SegmentedControl](modules/SegmentedControl.md)
626. [Select.test](modules/Select.test.md)
627. [SlideOverDrawer](modules/SlideOverDrawer.md)
628. [StickyRail](modules/StickyRail.md)
629. [ViewSwitch](modules/ViewSwitch.md)
630. [index](modules/index.md)
631. [tone](modules/tone.md)
632. [projectStatusStyles](modules/projectStatusStyles.md)
633. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
634. [Pill](modules/Pill.md)
635. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
636. [tone.test](modules/tone.test.md)
637. [agentDispatch](modules/agentDispatch.md)
638. [taskRowParts](modules/taskRowParts.md)
639. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
640. [connectAgent](modules/connectAgent.md)
641. [manifestLocations](modules/manifestLocations.md)
642. [manifestLocations.test](modules/manifestLocations.test.md)
643. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
644. [AgentTeamStepList](modules/AgentTeamStepList.md)
645. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
646. [statusScopes](modules/statusScopes.md)
647. [statusScopes.test](modules/statusScopes.test.md)
648. [firstRunSteps](modules/firstRunSteps.md)
649. [getStartedVisibility](modules/getStartedVisibility.md)
650. [sampleProject.fixture](modules/sampleProject.fixture.md)
651. [sampleProjectStore](modules/sampleProjectStore.md)
652. [setupReturn](modules/setupReturn.md)
653. [accountMenuRow](modules/accountMenuRow.md)
654. [credentialRemount](modules/credentialRemount.md)
655. [identityContext](modules/identityContext.md)
656. [useProjectEditAccess](modules/useProjectEditAccess.md)
657. [mutationFeedback](modules/mutationFeedback.md)
658. [overviewTaskThread](modules/overviewTaskThread.md)
659. [planningMasters_masters](modules/planningMasters_masters.md)
660. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
661. [planningReturn](modules/planningReturn.md)
662. [planCheckpoints](modules/planCheckpoints.md)
663. [planCheckpoints.test](modules/planCheckpoints.test.md)
664. [planningTaskIssues](modules/planningTaskIssues.md)
665. [atRiskReasons](modules/atRiskReasons.md)
666. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
667. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
668. [scheduleEvidence](modules/scheduleEvidence.md)
669. [useIterationPanels](modules/useIterationPanels.md)
670. [scopeStore](modules/scopeStore.md)
671. [taskTransitions](modules/taskTransitions.md)
672. [taskTransitions.test](modules/taskTransitions.test.md)
673. [useLiveWindow](modules/useLiveWindow.md)
674. [workQueryFreshness](modules/workQueryFreshness.md)
675. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
676. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
677. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
678. [emptyStates](modules/emptyStates.md)
679. [emptyStates.test](modules/emptyStates.test.md)
680. [firstRun](modules/firstRun.md)
681. [landing.en](modules/landing.en.md)
682. [landing.ru](modules/landing.ru.md)
683. [literals.ru](modules/literals.ru.md)
684. [pagination](modules/pagination.md)
685. [plan.ru](modules/plan.ru.md)
686. [planSchedule](modules/planSchedule.md)
687. [planWork](modules/planWork.md)
688. [planningInputMessages](modules/planningInputMessages.md)
689. [surfaces.ru](modules/surfaces.ru.md)
690. [teamwork.en](modules/teamwork.en.md)
691. [teamwork.ru](modules/teamwork.ru.md)
692. [timeEntries](modules/timeEntries.md)
693. [resources.en](modules/resources.en.md)
694. [agentDispatch.test](modules/agentDispatch.test.md)
695. [englishNames.test](modules/englishNames.test.md)
696. [i18n](modules/i18n.md)
697. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
698. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
699. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
700. [triageUtils](modules/triageUtils.md)
701. [StatusPill](modules/StatusPill.md)
702. [TriageToolbar](modules/TriageToolbar.md)
703. [dateLocale](modules/dateLocale.md)
704. [InteractiveCalendar](modules/InteractiveCalendar.md)
705. [formatsAndWording.test](modules/formatsAndWording.test.md)
706. [planWork.test](modules/planWork.test.md)
707. [resources.ru](modules/resources.ru.md)
708. [i18n.test](modules/i18n.test.md)
709. [russianNames.test](modules/russianNames.test.md)
710. [schedulingDisplay](modules/schedulingDisplay.md)
711. [seedDisplay](modules/seedDisplay.md)
712. [SavedViewsControl](modules/SavedViewsControl.md)
713. [seedDisplay.test](modules/seedDisplay.test.md)
714. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
715. [destinations](modules/destinations.md)
716. [legacyPaths](modules/legacyPaths.md)
717. [LegacyRedirect](modules/LegacyRedirect.md)
718. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
719. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
720. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
721. [routeModules](modules/routeModules.md)
722. [DocumentMetadata](modules/DocumentMetadata.md)
723. [destinations.test](modules/destinations.test.md)
724. [helpContexts](modules/helpContexts.md)
725. [helpContexts.test](modules/helpContexts.test.md)
726. [scopeParams](modules/scopeParams.md)
727. [namedIteration](modules/namedIteration.md)
728. [namedIteration.test](modules/namedIteration.test.md)
729. [workScope](modules/workScope.md)
730. [useScopeLink](modules/useScopeLink.md)
731. [Breadcrumbs](modules/Breadcrumbs.md)
732. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
733. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
734. [PlanReturnBar](modules/PlanReturnBar.md)
735. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
736. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
737. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
738. [SetupReturnBar](modules/SetupReturnBar.md)
739. [useScopeLink.test](modules/useScopeLink.test.md)
740. [workScope.test](modules/workScope.test.md)
741. [scopeParams.check.test](modules/scopeParams.check.test.md)
742. [workspaces](modules/workspaces.md)
743. [workspaces.test](modules/workspaces.test.md)
744. [LandingPage](modules/LandingPage.md)
745. [NotFoundPage](modules/NotFoundPage.md)
746. [healthService](modules/healthService.md)
747. [SystemHealthPanel](modules/SystemHealthPanel.md)
748. [iterationStore](modules/iterationStore.md)
749. [iterationStore.test](modules/iterationStore.test.md)
750. [themeStore](modules/themeStore.md)
751. [BareLayout](modules/BareLayout.md)
752. [colorRoles.test](modules/colorRoles.test.md)
753. [planning-masters.test](modules/planning-masters.test.md)
754. [accessibilityInvariants](modules/accessibilityInvariants.md)
755. [modelAwareRouting](modules/modelAwareRouting.md)
756. [taskDetail](modules/taskDetail.md)
757. [lintRules.test](modules/lintRules.test.md)
758. [pageChrome](modules/pageChrome.md)
759. [renderWithProviders](modules/renderWithProviders.md)
760. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
761. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
762. [BareLayout.test](modules/BareLayout.test.md)
763. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
764. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
765. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
766. [FilterBar.test](modules/FilterBar.test.md)
767. [OverflowMenu.test](modules/OverflowMenu.test.md)
768. [PageLayout.test](modules/PageLayout.test.md)
769. [ViewSwitch.test](modules/ViewSwitch.test.md)
770. [LandingPage.test](modules/LandingPage.test.md)
771. [renderWithProviders.test](modules/renderWithProviders.test.md)
772. [routeRegistry](modules/routeRegistry.md)
773. [setup](modules/setup.md)
774. [types_agent](modules/types_agent.md)
775. [analyticsScope](modules/analyticsScope.md)
776. [types_calendar](modules/types_calendar.md)
777. [deliveryMetrics](modules/deliveryMetrics.md)
778. [emailSettings](modules/emailSettings.md)
779. [executionUsage](modules/executionUsage.md)
780. [types_gantt](modules/types_gantt.md)
781. [types_github](modules/types_github.md)
782. [types_iteration](modules/types_iteration.md)
783. [types_label](modules/types_label.md)
784. [outboundWebhook](modules/outboundWebhook.md)
785. [types_project](modules/types_project.md)
786. [types_release](modules/types_release.md)
787. [requestSource](modules/requestSource.md)
788. [savedView](modules/savedView.md)
789. [schedulingRules](modules/schedulingRules.md)
790. [EffortModifierCard](modules/EffortModifierCard.md)
791. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
792. [SchedulingPassCard](modules/SchedulingPassCard.md)
793. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
794. [systemSettings](modules/systemSettings.md)
795. [types_task](modules/types_task.md)
796. [types_team](modules/types_team.md)
797. [types_template](modules/types_template.md)
798. [types_triage](modules/types_triage.md)
799. [workMetrics](modules/workMetrics.md)
800. [agentAccess](modules/agentAccess.md)
801. [useAgentAccess](modules/useAgentAccess.md)
802. [apiError](modules/apiError.md)
803. [QueryState](modules/QueryState.md)
804. [taskEditorContract](modules/taskEditorContract.md)
805. [TaskBriefEditor](modules/TaskBriefEditor.md)
806. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
807. [TriageDraftPreview](modules/TriageDraftPreview.md)
808. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
809. [mutationFeedback.test](modules/mutationFeedback.test.md)
810. [adminAccess](modules/adminAccess.md)
811. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
812. [useAdminAccess](modules/useAdminAccess.md)
813. [api](modules/api.md)
814. [identityService](modules/identityService.md)
815. [NativeConnectionPage](modules/NativeConnectionPage.md)
816. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
817. [adminAccessService](modules/adminAccessService.md)
818. [AdminAccessPanel](modules/AdminAccessPanel.md)
819. [AdminAccessGate](modules/AdminAccessGate.md)
820. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
821. [agentService](modules/agentService.md)
822. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
823. [useWaitingAgents](modules/useWaitingAgents.md)
824. [agentService.test](modules/agentService.test.md)
825. [deliveryMetricsService](modules/deliveryMetricsService.md)
826. [discussionService](modules/discussionService.md)
827. [emailSettingsService](modules/emailSettingsService.md)
828. [executionUsageService](modules/executionUsageService.md)
829. [ganttService](modules/ganttService.md)
830. [githubService](modules/githubService.md)
831. [labelService](modules/labelService.md)
832. [LabelSelector](modules/LabelSelector.md)
833. [outboundWebhookService](modules/outboundWebhookService.md)
834. [planShareService](modules/planShareService.md)
835. [planningInputService](modules/planningInputService.md)
836. [usePlanningObservation](modules/usePlanningObservation.md)
837. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
838. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
839. [calendarService](modules/calendarService.md)
840. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
841. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
842. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
843. [PersonCapacity](modules/PersonCapacity.md)
844. [PersonCapacity.test](modules/PersonCapacity.test.md)
845. [exportService](modules/exportService.md)
846. [IterationImportDialog](modules/IterationImportDialog.md)
847. [iterationService](modules/iterationService.md)
848. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
849. [planProgress.test](modules/planProgress.test.md)
850. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
851. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
852. [useWorkScope](modules/useWorkScope.md)
853. [useAnalyticsScope](modules/useAnalyticsScope.md)
854. [useWorkScope.test](modules/useWorkScope.test.md)
855. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
856. [IdentityProvider](modules/IdentityProvider.md)
857. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
858. [useLiveWindow.test](modules/useLiveWindow.test.md)
859. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
860. [planningInputService.test](modules/planningInputService.test.md)
861. [projectService](modules/projectService.md)
862. [AddMilestoneModal](modules/AddMilestoneModal.md)
863. [SetDatesPopover](modules/SetDatesPopover.md)
864. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
865. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
866. [CreateProjectModal](modules/CreateProjectModal.md)
867. [FirstRunLanding](modules/FirstRunLanding.md)
868. [useFirstRunProgress](modules/useFirstRunProgress.md)
869. [useGetStarted](modules/useGetStarted.md)
870. [useNextSetupAction](modules/useNextSetupAction.md)
871. [NextStepEmptyState](modules/NextStepEmptyState.md)
872. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
873. [releaseService](modules/releaseService.md)
874. [requestSourceService](modules/requestSourceService.md)
875. [savedViewService](modules/savedViewService.md)
876. [schedulingRulesService](modules/schedulingRulesService.md)
877. [sessionService](modules/sessionService.md)
878. [snapshotService](modules/snapshotService.md)
879. [snapshotVersions.test](modules/snapshotVersions.test.md)
880. [systemSettingsService](modules/systemSettingsService.md)
881. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
882. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
883. [taskService](modules/taskService.md)
884. [DeliveryDependencies](modules/DeliveryDependencies.md)
885. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
886. [ImportTasksModal](modules/ImportTasksModal.md)
887. [MetricCount](modules/MetricCount.md)
888. [TaskContextSummary](modules/TaskContextSummary.md)
889. [TaskDependencySelector](modules/TaskDependencySelector.md)
890. [TaskMergeDialog](modules/TaskMergeDialog.md)
891. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
892. [TaskPostponeForm](modules/TaskPostponeForm.md)
893. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
894. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
895. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
896. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
897. [useAgentRowFacts](modules/useAgentRowFacts.md)
898. [useTaskReviewer](modules/useTaskReviewer.md)
899. [TaskReviewer](modules/TaskReviewer.md)
900. [TriageActionModal](modules/TriageActionModal.md)
901. [overviewBacklog](modules/overviewBacklog.md)
902. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
903. [teamService](modules/teamService.md)
904. [TeamForm](modules/TeamForm.md)
905. [TeamForm.test](modules/TeamForm.test.md)
906. [capacityMutations](modules/capacityMutations.md)
907. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
908. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
909. [GanttBarInputs](modules/GanttBarInputs.md)
910. [AssigneePicker](modules/AssigneePicker.md)
911. [useTaskRowEdits](modules/useTaskRowEdits.md)
912. [useIterationRowData](modules/useIterationRowData.md)
913. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
914. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
915. [ImportTeamModal](modules/ImportTeamModal.md)
916. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
917. [VacationCsvImport](modules/VacationCsvImport.md)
918. [sampleProject](modules/sampleProject.md)
919. [SampleProjectAction](modules/SampleProjectAction.md)
920. [LocalProfilePicker](modules/LocalProfilePicker.md)
921. [GetStartedPanel](modules/GetStartedPanel.md)
922. [AccountMenu](modules/AccountMenu.md)
923. [UserSessionBadge](modules/UserSessionBadge.md)
924. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
925. [IdentityProvider.test](modules/IdentityProvider.test.md)
926. [assignmentOptions](modules/assignmentOptions.md)
927. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
928. [templateService](modules/templateService.md)
929. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
930. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
931. [timeEntryService](modules/timeEntryService.md)
932. [useTimeEntries](modules/useTimeEntries.md)
933. [timeEntryService.test](modules/timeEntryService.test.md)
934. [triageService](modules/triageService.md)
935. [AppSidebar](modules/AppSidebar.md)
936. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
937. [AppSidebar.test](modules/AppSidebar.test.md)
938. [QuickCapture](modules/QuickCapture.md)
939. [QuickCapture.test](modules/QuickCapture.test.md)
940. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
941. [usePlanningReadiness](modules/usePlanningReadiness.md)
942. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
943. [planningScope.test](modules/planningScope.test.md)
944. [workspaceApi](modules/workspaceApi.md)
945. [pageChrome.test](modules/pageChrome.test.md)
946. [apiError.routing.test](modules/apiError.routing.test.md)
947. [copyText](modules/copyText.md)
948. [focusLifecycle](modules/focusLifecycle.md)
949. [focusLifecycle.test](modules/focusLifecycle.test.md)
950. [formatDate](modules/formatDate.md)
951. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
952. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
953. [VacationManager](modules/VacationManager.md)
954. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
955. [IterationForm](modules/IterationForm.md)
956. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
957. [IterationForm.test](modules/IterationForm.test.md)
958. [ScopeBar](modules/ScopeBar.md)
959. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
960. [ScopeBar.test](modules/ScopeBar.test.md)
961. [NotificationsPanel](modules/NotificationsPanel.md)
962. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
963. [PlanShareSection](modules/PlanShareSection.md)
964. [PlanReviewSection](modules/PlanReviewSection.md)
965. [PlanShareSection.test](modules/PlanShareSection.test.md)
966. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
967. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
968. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
969. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
970. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
971. [TaskDiscussion](modules/TaskDiscussion.md)
972. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
973. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
974. [TaskReviewHistory](modules/TaskReviewHistory.md)
975. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
976. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
977. [TimeEntriesReport](modules/TimeEntriesReport.md)
978. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
979. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
980. [ModelCatalog](modules/ModelCatalog.md)
981. [RuntimeIdentity](modules/RuntimeIdentity.md)
982. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
983. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
984. [ConnectionSteps](modules/ConnectionSteps.md)
985. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
986. [TeamProfileManager](modules/TeamProfileManager.md)
987. [TeamDirectory](modules/TeamDirectory.md)
988. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
989. [TriageRow](modules/TriageRow.md)
990. [TriageList](modules/TriageList.md)
991. [TriageList.test](modules/TriageList.test.md)
992. [TriageSuggestions](modules/TriageSuggestions.md)
993. [planEvidence](modules/planEvidence.md)
994. [PlanSharePage](modules/PlanSharePage.md)
995. [PlanSharePage.test](modules/PlanSharePage.test.md)
996. [scopedPageRender.test](modules/scopedPageRender.test.md)
997. [graphLimitError](modules/graphLimitError.md)
998. [modelRouting](modules/modelRouting.md)
999. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
1000. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
1001. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
1002. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
1003. [modelRouting.test](modules/modelRouting.test.md)
1004. [protectedQueries](modules/protectedQueries.md)
1005. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
1006. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
1007. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
1008. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
1009. [AgentAccessPanel](modules/AgentAccessPanel.md)
1010. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
1011. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
1012. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
1013. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1014. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1015. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1016. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1017. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1018. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1019. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1020. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1021. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1022. [usePipeline](modules/usePipeline.md)
1023. [AgentModelAdministration](modules/AgentModelAdministration.md)
1024. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1025. [TeamPage](modules/TeamPage.md)
1026. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1027. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1028. [TeamPage.test](modules/TeamPage.test.md)
1029. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1030. [routingCheck](modules/routingCheck.md)
1031. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1032. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1033. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1034. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1035. [TaskReassign](modules/TaskReassign.md)
1036. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1037. [TaskSelectionBar](modules/TaskSelectionBar.md)
1038. [safeUrl](modules/safeUrl.md)
1039. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1040. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1041. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1042. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1043. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1044. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1045. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1046. [TriageDetailPanel](modules/TriageDetailPanel.md)
1047. [TriageConvertSource](modules/TriageConvertSource.md)
1048. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1049. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1050. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1051. [ContextHelp](modules/ContextHelp.md)
1052. [AppTopNav](modules/AppTopNav.md)
1053. [AppTopNav.test](modules/AppTopNav.test.md)
1054. [ContextHelp.test](modules/ContextHelp.test.md)
1055. [shellViewport.test](modules/shellViewport.test.md)
1056. [AccountMenu.test](modules/AccountMenu.test.md)
1057. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1058. [SettingsPage](modules/SettingsPage.md)
1059. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1060. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1061. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1062. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1063. [taskFilterDefaults](modules/taskFilterDefaults.md)
1064. [TaskFiltersBar](modules/TaskFiltersBar.md)
1065. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1066. [taskViewParams](modules/taskViewParams.md)
1067. [taskViewParams.test](modules/taskViewParams.test.md)
1068. [taskViewState](modules/taskViewState.md)
1069. [savedViewState](modules/savedViewState.md)
1070. [useSavedViewManager](modules/useSavedViewManager.md)
1071. [savedViewState.test](modules/savedViewState.test.md)
1072. [taskFilters](modules/taskFilters.md)
1073. [taskFilters.test](modules/taskFilters.test.md)
1074. [taskState](modules/taskState.md)
1075. [ReleaseForm](modules/ReleaseForm.md)
1076. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1077. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1078. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1079. [StatusChangeControl](modules/StatusChangeControl.md)
1080. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1081. [TaskWorkPanel](modules/TaskWorkPanel.md)
1082. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1083. [TaskPostponement.test](modules/TaskPostponement.test.md)
1084. [TaskReadView](modules/TaskReadView.md)
1085. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1086. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1087. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1088. [TaskReadView.test](modules/TaskReadView.test.md)
1089. [TaskReassign.test](modules/TaskReassign.test.md)
1090. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1091. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1092. [taskSearchResults](modules/taskSearchResults.md)
1093. [CommandMenu](modules/CommandMenu.md)
1094. [AppShell](modules/AppShell.md)
1095. [App](modules/App.md)
1096. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1097. [AppShell.test](modules/AppShell.test.md)
1098. [CommandMenu.test](modules/CommandMenu.test.md)
1099. [taskStateChip](modules/taskStateChip.md)
1100. [KanbanCard](modules/KanbanCard.md)
1101. [KanbanColumn](modules/KanbanColumn.md)
1102. [KanbanColumn.test](modules/KanbanColumn.test.md)
1103. [TaskRow](modules/TaskRow.md)
1104. [StoppedWork.test](modules/StoppedWork.test.md)
1105. [TaskRow.test](modules/TaskRow.test.md)
1106. [src_main](modules/src_main.md)
1107. [SettingsPage.test](modules/SettingsPage.test.md)
1108. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1109. [teamMemberLabels](modules/teamMemberLabels.md)
1110. [InitiativeForm](modules/InitiativeForm.md)
1111. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1112. [RoadmapView](modules/RoadmapView.md)
1113. [RoadmapView.test](modules/RoadmapView.test.md)
1114. [sampleProject.test](modules/sampleProject.test.md)
1115. [templateDefaults](modules/templateDefaults.md)
1116. [ProjectForm](modules/ProjectForm.md)
1117. [ProjectForm.test](modules/ProjectForm.test.md)
1118. [TaskForm](modules/TaskForm.md)
1119. [AssigneePicker.test](modules/AssigneePicker.test.md)
1120. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1121. [BacklogPanel](modules/BacklogPanel.md)
1122. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1123. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1124. [TaskEditDrawer](modules/TaskEditDrawer.md)
1125. [GanttChart](modules/GanttChart.md)
1126. [GanttChart.test](modules/GanttChart.test.md)
1127. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1128. [ProjectTaskTree](modules/ProjectTaskTree.md)
1129. [ProjectTasksTab](modules/ProjectTasksTab.md)
1130. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1131. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1132. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1133. [TaskForm.test](modules/TaskForm.test.md)
1134. [TaskFormSections.test](modules/TaskFormSections.test.md)
1135. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1136. [GanttPage](modules/GanttPage.md)
1137. [GanttPage.test](modules/GanttPage.test.md)
1138. [MyWorkPage](modules/MyWorkPage.md)
1139. [MyWorkPage.test](modules/MyWorkPage.test.md)
1140. [TriagePage](modules/TriagePage.md)
1141. [TriagePage.test](modules/TriagePage.test.md)
1142. [ganttChrome.test](modules/ganttChrome.test.md)
1143. [visibleWork](modules/visibleWork.md)
1144. [KanbanBoard](modules/KanbanBoard.md)
1145. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1146. [KanbanBoard.test](modules/KanbanBoard.test.md)
1147. [TaskList](modules/TaskList.md)
1148. [TaskList.test](modules/TaskList.test.md)
1149. [overviewSignals](modules/overviewSignals.md)
1150. [PipelineView](modules/PipelineView.md)
1151. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1152. [overviewSignals.test](modules/overviewSignals.test.md)
1153. [TasksPage](modules/TasksPage.md)
1154. [backlogScope.test](modules/backlogScope.test.md)
1155. [TasksPage.board.test](modules/TasksPage.board.test.md)
1156. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1157. [TasksPage.test](modules/TasksPage.test.md)
1158. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1159. [visibleWork.test](modules/visibleWork.test.md)
1160. [workNumbers](modules/workNumbers.md)
1161. [OnTrackSummary](modules/OnTrackSummary.md)
1162. [StatusDistribution](modules/StatusDistribution.md)
1163. [IterationOutlook.test](modules/IterationOutlook.test.md)
1164. [CapacityTable](modules/CapacityTable.md)
1165. [TeamList](modules/TeamList.md)
1166. [CapacitySection](modules/CapacitySection.md)
1167. [CapacitySection.test](modules/CapacitySection.test.md)
1168. [IterationCapacityLine](modules/IterationCapacityLine.md)
1169. [TeamList.test](modules/TeamList.test.md)
1170. [IterationList](modules/IterationList.md)
1171. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1172. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1173. [PlanBlockersSection](modules/PlanBlockersSection.md)
1174. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1175. [PlanScheduleSection](modules/PlanScheduleSection.md)
1176. [PlanWorkSection](modules/PlanWorkSection.md)
1177. [projectDetailShared](modules/projectDetailShared.md)
1178. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1179. [MilestonesSection](modules/MilestonesSection.md)
1180. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1181. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1182. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1183. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1184. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1185. [WorkMetricsLine](modules/WorkMetricsLine.md)
1186. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1187. [MetricCount.test](modules/MetricCount.test.md)
1188. [planningLinks.test](modules/planningLinks.test.md)
1189. [AnalyticsPage](modules/AnalyticsPage.md)
1190. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1191. [scopedPages.test](modules/scopedPages.test.md)
1192. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1193. [OverviewPage](modules/OverviewPage.md)
1194. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1195. [OverviewPage.test](modules/OverviewPage.test.md)
1196. [PlanPage](modules/PlanPage.md)
1197. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1198. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1199. [PlanIterations.test](modules/PlanIterations.test.md)
1200. [PlanPage.test](modules/PlanPage.test.md)
1201. [ProjectDetailPage](modules/ProjectDetailPage.md)
1202. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1203. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1204. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1205. [ProjectsPage](modules/ProjectsPage.md)
1206. [ProjectsPage.test](modules/ProjectsPage.test.md)
1207. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1208. [vite.config](modules/vite.config.md)
1209. [vitest.config](modules/vitest.config.md)
1210. [create_agent_actor](modules/create_agent_actor.md)
1211. [generate_workchord_keys](modules/generate_workchord_keys.md)
1212. [setup_agent_team](modules/setup_agent_team.md)
1213. [build_agent_skills](modules/build_agent_skills.md)
1214. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1215. [android_qualification](modules/android_qualification.md)
1216. [android_web_peer](modules/android_web_peer.md)
1217. [apt_runtime](modules/apt_runtime.md)
1218. [browser_performance](modules/browser_performance.md)
1219. [browser_planning_inputs](modules/browser_planning_inputs.md)
1220. [browser_worker](modules/browser_worker.md)
1221. [browser_managed_work](modules/browser_managed_work.md)
1222. [browser_write_readback](modules/browser_write_readback.md)
1223. [check_markdown_links](modules/check_markdown_links.md)
1224. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1225. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1226. [ci_runtime](modules/ci_runtime.md)
1227. [classify_change_scope](modules/classify_change_scope.md)
1228. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1229. [postgres_runtime](modules/postgres_runtime.md)
1230. [qualify_iteration_job](modules/qualify_iteration_job.md)
1231. [run_android_checks](modules/run_android_checks.md)
1232. [run_disposable_checks](modules/run_disposable_checks.md)
1233. [select_backend_tests](modules/select_backend_tests.md)
1234. [serve_disposable_api](modules/serve_disposable_api.md)
1235. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1236. [test_apt_runtime](modules/test_apt_runtime.md)
1237. [test_check_markdown_links](modules/test_check_markdown_links.md)
1238. [test_ci_runtime](modules/test_ci_runtime.md)
1239. [test_classify_change_scope](modules/test_classify_change_scope.md)
1240. [test_database_shards](modules/test_database_shards.md)
1241. [test_native_runtimes](modules/test_native_runtimes.md)
1242. [test_select_backend_tests](modules/test_select_backend_tests.md)
1243. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1244. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1245. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1246. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1247. [generate_client_contract](modules/generate_client_contract.md)
1248. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1249. [load_common](modules/load_common.md)
1250. [collect](modules/collect.md)
1251. [result](modules/result.md)
1252. [compare](modules/compare.md)
1253. [finalize](modules/finalize.md)
1254. [qualify](modules/qualify.md)
1255. [resilience](modules/resilience.md)
1256. [run](modules/run.md)
1257. [seal](modules/seal.md)
1258. [seed](modules/seed.md)
1259. [source_binding](modules/source_binding.md)
1260. [local_baseline](modules/local_baseline.md)
1261. [service_worksets](modules/service_worksets.md)
1262. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1263. [isolated_rehearsal](modules/isolated_rehearsal.md)
1264. [seed_adoption_env](modules/seed_adoption_env.md)
1265. [write_deployment_record](modules/write_deployment_record.md)

## Module-level side effects

| Module | Import-time calls |
|--------|-------------------|
| [acceptance_artifacts](modules/acceptance_artifacts.md) | `RECEIPT_NAME = re.compile`, `PUBLIC_PIN_NAME = re.compile` |
| [build_identity](modules/build_identity.md) | `BUILD_IDENTITY_PATH = Path` |
| [app_database](modules/app_database.md) | `settings = get_settings`, `database_configuration = parse_database_configuration`, `engine = create_async_engine`, `install_database_instrumentation`, `async_session_maker = async_sessionmaker` |
| [database_config](modules/database_config.md) | `_POSTGRESQL_CONNECTION_QUERY_KEYS = frozenset`, `_APPLICATION_NAME_PATTERN = re.compile`, `_POSTGRESQL_ROLE_PATTERN = re.compile` |
| [catalog](modules/catalog.md) | `TARGET_OWNED_TABLES = frozenset`, `TEXT_JSON_COLUMNS = frozenset` |
| [database_migration_closeout](modules/database_migration_closeout.md) | `POSTGRESQL_VERSION_PATTERN = re.compile`, `SAFE_IDENTIFIER_PATTERN = re.compile`, `APPLICATION_VERSION_PATTERN = re.compile`, `RELEASE_GATE_IDS = tuple`, `NON_WAIVABLE_TASKS = frozenset`, `NON_WAIVABLE_GATES = frozenset` |
| [database_migration_cutover](modules/database_migration_cutover.md) | `SHA256_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `IMAGE_PATTERN = re.compile`, `GATE_IDS = tuple`, `OPERATOR_ROLES = frozenset`, `DOCUMENTATION_CHECKS = frozenset`, `QUALIFICATION_GATES = frozenset` |
| [source](modules/source.md) | `DRAIN_EVIDENCE_MAX_AGE = timedelta` |
| [transfer](modules/transfer.md) | `MIGRATION_LOADER_LOCK_NAMESPACE = int.from_bytes`, `REPAIR_OWNED_TABLES = frozenset` |
| [database_runtime](modules/database_runtime.md) | `logger = logging.getLogger`, `T = TypeVar`, `RETRYABLE_TRANSACTION_SQLSTATES = frozenset`, `RETRYABLE_CONNECTION_SQLSTATES = frozenset` |
| [app_main](modules/app_main.md) | `settings = get_settings`, `app = FastAPI`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.add_middleware`, `app.add_middleware`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `app.include_router`, `mount_mcp_http` |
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
| [routers_identity](modules/routers_identity.md) | `router = APIRouter` |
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
| [schemas_task](modules/schemas_task.md) | `TaskResponse.model_rebuild` |
| [agent_readiness](modules/agent_readiness.md) | `DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset`, `DESCRIPTION_SIGNAL_PATTERN = re.compile`, `BULLET_PATTERN = re.compile` |
| [agent_routing_observability](modules/agent_routing_observability.md) | `MAX_ROUTING_OPERATIONAL_EXCLUSIONS = min`, `_COMMON_FIELDS = frozenset`, `_INTEGER_FIELDS = frozenset`, `_BOOLEAN_FIELDS = frozenset`, `_DIGEST_FIELDS = frozenset`, `_CODE_LIST_FIELDS = frozenset`, `_EXCLUSION_FIELDS = frozenset` |
| [agent_routing_policy](modules/agent_routing_policy.md) | `MODEL_FAILURE_CATEGORIES = frozenset`, `SERVER_OWNED_ROUTING_SNAPSHOT_SCHEMAS = frozenset`, `CONTEXT_TIER_ORDER = MappingProxyType`, `EFFORT_ORDER = MappingProxyType`, `COST_TIER_ORDER = MappingProxyType`, `LATENCY_TIER_ORDER = MappingProxyType`, `DIFFICULTY_BAND_ORDER = MappingProxyType`, `REVIEW_MODE_ORDER = MappingProxyType`, `ROUTING_SKILL_KEYS = frozenset`, `CAPABILITY_LABEL_SKILL_KEYS = MappingProxyType`, `REASON_CODE_RULES = MappingProxyType`, `ASSESSMENT_REASON_CODES = frozenset`, `VALID_ASSIGNMENT_INTENTS = MappingProxyType` |
| [agent_routing_rollout](modules/agent_routing_rollout.md) | `_BLOCKER_CODE_PATTERN = re.compile`, `_TOPOLOGY_ID_PATTERN = re.compile`, `_topology_readiness_context = ContextVar` |
| [agent_service](modules/agent_service.md) | `ALL_AGENT_SCOPES = sorted` |
| [agent_skill_bundle_service](modules/agent_skill_bundle_service.md) | `logger = logging.getLogger` |
| [agent_team_setup_service](modules/agent_team_setup_service.md) | `CALLER_PRESENCE_BLOCKERS = frozenset` |
| [agent_work_service](modules/agent_work_service.md) | `logger = logging.getLogger` |
| [assignee_recommendation_service](modules/assignee_recommendation_service.md) | `TOKEN_PATTERN = re.compile` |
| [email_settings_service](modules/email_settings_service.md) | `logger = logging.getLogger` |
| [execution_planning_window](modules/execution_planning_window.md) | `PLANNING_ONLY_FIELDS = frozenset` |
| [github_status_service](modules/github_status_service.md) | `logger = logging.getLogger` |
| [import_review_service](modules/import_review_service.md) | `_DIGEST_PATTERN = re.compile` |
| [language_service](modules/language_service.md) | `_CYRILLIC_RE = re.compile`, `_LATIN_RE = re.compile`, `logger = logging.getLogger` |
| [llm_service](modules/llm_service.md) | `logger = logging.getLogger` |
| [maintenance_window_service](modules/maintenance_window_service.md) | `MAX_WINDOW = timedelta` |
| [notification_service](modules/notification_service.md) | `logger = logging.getLogger` |
| [outbound_webhook_service](modules/outbound_webhook_service.md) | `logger = logging.getLogger` |
| [planning_window_reconciliation](modules/planning_window_reconciliation.md) | `_EVIDENCE_DIGEST = re.compile`, `_SNAPSHOT_CACHE = OrderedDict`, `_CACHE_LOCK = Lock` |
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
| [test_catalog_effort_migration](modules/test_catalog_effort_migration.md) | `_CATALOG_ROW = text` |
| [test_populated_history_migration](modules/test_populated_history_migration.md) | `PROJECTS_CREATED = datetime` |
| [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md) | `_CONTRACT_ROW = text` |
| [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md) | `_CATALOG_ROW = text`, `_KEY_ROW = text` |
| [test_task_postponement_migration](modules/test_task_postponement_migration.md) | `AT = datetime` |
| [test_task_supersession_migration](modules/test_task_supersession_migration.md) | `MIGRATION = importlib.import_module` |
| [test_android_cleanup](modules/test_android_cleanup.md) | `sys.path.insert` |
| [test_load_seed_postgresql](modules/test_load_seed_postgresql.md) | `sys.path.insert` |
| [test_load_tooling](modules/test_load_tooling.md) | `sys.path.insert` |
| [test_routing_evidence](modules/test_routing_evidence.md) | `sys.path.insert` |
| [support_database](modules/support_database.md) | `TEST_DATABASE_PATTERN = re.compile`, `TEST_RUNTIME_ROLE_PATTERN = re.compile`, `DEFAULT_POSTGRES_HOSTS = frozenset`, `ADMIN_DATABASES = frozenset` |
| [test_agent_discovery_report](modules/test_agent_discovery_report.md) | `NOW = datetime.fromisoformat` |
| [test_agent_key_delivery](modules/test_agent_key_delivery.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module`, `posix_only = pytest.mark.skipif` |
| [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md) | `_PROVISION_SPEC = importlib.util.spec_from_file_location`, `provision_actor = importlib.util.module_from_spec`, `_PROVISION_SPEC.loader.exec_module` |
| [test_agent_routing_service](modules/test_agent_routing_service.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md) | `pytestmark = pytest.mark.usefixtures`, `_FIXED_NOW = datetime` |
| [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_agent_team_setup](modules/test_agent_team_setup.md) | `pytestmark = pytest.mark.usefixtures`, `both_databases = pytest.mark.parametrize` |
| [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md) | `SPEC = importlib.util.spec_from_file_location`, `setup_agent_team = importlib.util.module_from_spec`, `SPEC.loader.exec_module` |
| [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md) | `FIXED_NOW = datetime` |
| [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md) | `FIXTURE = json.loads` |
| [test_dependency_date_cascade](modules/test_dependency_date_cascade.md) | `PLANNED_START = date`, `LATER_START = date` |
| [test_execution_reconciliation](modules/test_execution_reconciliation.md) | `database_engines = pytest.mark.parametrize` |
| [test_iteration_hooks](modules/test_iteration_hooks.md) | `CLI = Path(sys.executable).with_name` |
| [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md) | `needs_docker = pytest.mark.skipif` |
| [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md) | `READ_NAME = re.compile` |
| [test_native_connections](modules/test_native_connections.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode` |
| [test_observer_sessions](modules/test_observer_sessions.md) | `CHALLENGE = base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b'=').decode`, `OBSERVER_CAP = timedelta`, `PERSON_CAP = timedelta` |
| [test_plan_checkpoints](modules/test_plan_checkpoints.md) | `READY = dict` |
| [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md) | `pytestmark = pytest.mark.usefixtures` |
| [test_refusal_next_steps](modules/test_refusal_next_steps.md) | `CODE_SHAPE = re.compile` |
| [test_review_provenance](modules/test_review_provenance.md) | `database_engines = pytest.mark.parametrize` |
| [test_review_provenance_transports](modules/test_review_provenance_transports.md) | `databases = pytest.mark.parametrize` |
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
| [GanttChart.test](modules/GanttChart.test.md) | `ganttServiceMock = hoisted`, `mock`, `mock`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |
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
| [PlanReturnBar.test](modules/PlanReturnBar.test.md) | `describe` |
| [PlanShareSection.test](modules/PlanShareSection.test.md) | `service = hoisted`, `mock`, `describe` |
| [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md) | `reader = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md) | `describe` |
| [ProjectForm.test](modules/ProjectForm.test.md) | `projects = hoisted`, `mock`, `mock`, `mock`, `planning = hoisted`, `mock`, `describe` |
| [ProjectForm](modules/ProjectForm.md) | `projectStatusValues = map`, `projectHealthValues = map` |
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
| [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md) | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md) | `mock`, `it` |
| [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md) | `describe` |
| [settingsFieldLabels.test](modules/settingsFieldLabels.test.md) | `describe` |
| [sharedUnlock](modules/sharedUnlock.md) | `SharedUnlockContext = createContext`, `SettingsReadOnlyContext = createContext` |
| [AssigneePicker.test](modules/AssigneePicker.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it` |
| [DeliveryDependencies.test](modules/DeliveryDependencies.test.md) | `mocks = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md) | `service = hoisted`, `tasks = hoisted`, `mock`, `mock`, `onTaskUpdated = fn`, `beforeEach`, `describe` |
| [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [KanbanBoard.test](modules/KanbanBoard.test.md) | `dragState = hoisted`, `taskServiceMock = hoisted`, `teamServiceMock = hoisted`, `planningMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [KanbanColumn.test](modules/KanbanColumn.test.md) | `mock`, `mock`, `describe`, `describe` |
| [MetricCount.test](modules/MetricCount.test.md) | `service = hoisted`, `mock`, `describe` |
| [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md) | `lookup = hoisted`, `mock`, `mock`, `beforeEach`, `it`, `it` |
| [PersonCapacity.test](modules/PersonCapacity.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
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
| [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `it` |
| [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md) | `history = hoisted`, `briefs = hoisted`, `reviews = hoisted`, `mock`, `describe`, `it`, `it` |
| [TaskFiltersBar.test](modules/TaskFiltersBar.test.md) | `mock`, `mock`, `mock`, `describe` |
| [TaskForm.test](modules/TaskForm.test.md) | `api = hoisted`, `mock`, `describe`, `describe` |
| [TaskFormSections.test](modules/TaskFormSections.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskList.test](modules/TaskList.test.md) | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe` |
| [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md) | `service = hoisted`, `mock`, `mock`, `describe` |
| [TaskPostponement.test](modules/TaskPostponement.test.md) | `service = hoisted`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReadView.brief.test](modules/TaskReadView.brief.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `it.each(['en', 'ru'])` |
| [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TaskReadView.test](modules/TaskReadView.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [TaskReassign.test](modules/TaskReassign.test.md) | `service = hoisted`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe` |
| [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [TaskReviewHistory.test](modules/TaskReviewHistory.test.md) | `mock`, `it` |
| [TaskRow.test](modules/TaskRow.test.md) | `describe` |
| [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md) | `service = hoisted`, `iterations = hoisted`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TaskTimelinePanel](modules/TaskTimelinePanel.md) | `t = bind`, `LOOPBACK_HOSTS = Set` |
| [TaskWorkPanel.test](modules/TaskWorkPanel.test.md) | `service = hoisted`, `mock`, `mock`, `describe`, `it`, `describe`, `describe`, `describe`, `it` |
| [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md) | `service = hoisted`, `mock`, `beforeEach`, `it`, `it`, `it`, `it`, `it`, `it.each([true, false])`, `it` |
| [assigneeDisplay.test](modules/assigneeDisplay.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |
| [taskDraftStorage.test](modules/taskDraftStorage.test.md) | `it` |
| [useDraftDismissal.test](modules/useDraftDismissal.test.md) | `it`, `describe`, `it` |
| [useSavedViewManager](modules/useSavedViewManager.md) | `t = bind` |
| [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md) | `agentServiceMock = hoisted`, `useAdminAccessMock = hoisted`, `mock`, `mock`, `describe`, `describe` |
| [AgentModelAdministration.test](modules/AgentModelAdministration.test.md) | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md) | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe` |
| [ConnectionSteps.test](modules/ConnectionSteps.test.md) | `describe` |
| [ImportTeamModal.test](modules/ImportTeamModal.test.md) | `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |
| [TeamProfileManager.test](modules/TeamProfileManager.test.md) | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe` |
| [directoryModel.test](modules/directoryModel.test.md) | `NOW = parse`, `describe` |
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
| [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md) | `SECRET_FIELDS = Set` |
| [manifestLocations.test](modules/manifestLocations.test.md) | `describe` |
| [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md) | `describe` |
| [agentTeamSetup_masters](modules/agentTeamSetup_masters.md) | `AGENT_TEAM_STEP_DEFINITIONS = map` |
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
| [MyWorkPage.test](modules/MyWorkPage.test.md) | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `it`, `it`, `it`, `it`, `it.each(['active', 'review', 'inbox'])`, `describe`, `describe`, `it.each(['active', 'queued', 'blocked', 'awaiting_review', 'review'])`, `it`, `it.each(['active', 'inbox'])`, `it`, `it`, `it` |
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
])`, `it`, `it`, `it`, `it`, `it`, `it`, `it.each(['project', 'release'] as const)` |
| [ProjectsPage.test](modules/ProjectsPage.test.md) | `projectServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `planningInputServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe`, `describe` |
| [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md) | `api = hoisted`, `mock`, `it`, `it` |
| [SettingsPage.labels.test](modules/SettingsPage.labels.test.md) | `adminAccessMock = hoisted`, `mock`, `emailMock = hoisted`, `mock`, `healthMock = hoisted`, `mock`, `calendarServiceMock = hoisted`, `planningMock = hoisted`, `mock`, `mock`, `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md) | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `verifyKey = hoisted`, `mock`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |
| [SettingsPage.test](modules/SettingsPage.test.md) | `themeStoreMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [SettingsPage](modules/SettingsPage.md) | `SETTINGS_SECTIONS = flatMap` |
| [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md) | `verifyKey = hoisted`, `mock`, `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.board.test](modules/TasksPage.board.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md) | `api = hoisted`, `access = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.test](modules/TasksPage.test.md) | `iterationServiceMock = hoisted`, `workScopeMock = hoisted`, `savedViewServiceMock = hoisted`, `taskServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |
| [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md) | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `describe`, `passStyles = Map`, `describe` |
| [TeamPage.test](modules/TeamPage.test.md) | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |
| [TeamPage.transport.test](modules/TeamPage.transport.test.md) | `services = hoisted`, `mock`, `mock`, `describe` |
| [TriagePage.test](modules/TriagePage.test.md) | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |
| [destinationEmptyStates.test](modules/destinationEmptyStates.test.md) | `beforeEach`, `afterEach`, `describe` |
| [agentService.test](modules/agentService.test.md) | `mock`, `mockedApi = mocked`, `describe` |
| [api](modules/api.md) | `api = create`, `use`, `use` |
| [planningInputService.test](modules/planningInputService.test.md) | `mock`, `beforeEach`, `it`, `it`, `it.each([
    { complete: false }, { resource_id: 8 }, { expected_revisions: { 1: 0 } },
    { expected_revisions: { 1: true } }, { expected_revisions: { '-1': 4 } }, { resource: { id: 8 } },
])` |
| [snapshotVersions.test](modules/snapshotVersions.test.md) | `mock`, `it` |
| [taskDependencyVersions.test](modules/taskDependencyVersions.test.md) | `mock`, `it` |
| [timeEntryService.test](modules/timeEntryService.test.md) | `api = hoisted`, `mock`, `beforeEach`, `it`, `it` |
| [iterationStore.test](modules/iterationStore.test.md) | `describe`, `describe`, `describe` |
| [iterationStore](modules/iterationStore.md) | `useIterationStore = assign` |
| [themeStore](modules/themeStore.md) | `useThemeStore = create<ThemeState>()` |
| [colorRoles.test](modules/colorRoles.test.md) | `css = readFileSync`, `describe` |
| [planning-masters.test](modules/planning-masters.test.md) | `planningMastersCss = readFileSync`, `agentTeamMasterSource = readFileSync`, `describe` |
| [accessibilityInvariants.test](modules/accessibilityInvariants.test.md) | `afterEach`, `describe`, `BARE_ROUTES = Set`, `describe` |
| [ganttChrome.test](modules/ganttChrome.test.md) | `services = hoisted`, `mock`, `mock`, `it` |
| [lintRules.test](modules/lintRules.test.md) | `eslint = ESLint`, `describe` |
| [pageChrome.test](modules/pageChrome.test.md) | `afterEach`, `describe` |
| [renderWithProviders.test](modules/renderWithProviders.test.md) | `describe` |
| [scopedPageRender.test](modules/scopedPageRender.test.md) | `describe` |
| [setup](modules/setup.md) | `afterEach` |
| [apiError.routing.test](modules/apiError.routing.test.md) | `describe` |
| [focusLifecycle.test](modules/focusLifecycle.test.md) | `describe` |
| [modelRouting.test](modules/modelRouting.test.md) | `describe` |
| [modelRouting](modules/modelRouting.md) | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |
| [savedViewState.test](modules/savedViewState.test.md) | `describe` |
| [taskFilters.test](modules/taskFilters.test.md) | `describe`, `describe`, `describe`, `describe`, `describe` |
| [teamMemberLabels](modules/teamMemberLabels.md) | `t = bind` |
| [visibleWork.test](modules/visibleWork.test.md) | `it`, `it`, `it` |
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
| [collect](modules/collect.md) | `sys.path.insert` |
| [compare](modules/compare.md) | `sys.path.insert` |
| [finalize](modules/finalize.md) | `sys.path.insert` |
| [qualify](modules/qualify.md) | `sys.path.insert`, `IMAGE_PATTERN = re.compile`, `COMMIT_PATTERN = re.compile`, `RUN_GATES = frozenset`, `REPORT_GATES = frozenset`, `SHA256_PATTERN = re.compile` |
| [resilience](modules/resilience.md) | `sys.path.insert` |
| [run](modules/run.md) | `sys.path.insert`, `RETRYABLE_STATUSES = frozenset` |
| [seal](modules/seal.md) | `sys.path.insert` |
| [seed](modules/seed.md) | `sys.path.insert` |
| [export_acceptance_artifacts](modules/export_acceptance_artifacts.md) | `sys.path.insert` |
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
| `create_lanes` | factory | [test_iteration_dispatch](modules/test_iteration_dispatch.md) |
| `setup` | wiring | [test_iteration_publish](modules/test_iteration_publish.md) |
| `create_empty_project_as_owner` | factory | [test_managed_authority](modules/test_managed_authority.md) |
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
