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
26. [cli_server_acceptance](modules/cli_server_acceptance.md)
27. [commands](modules/commands.md)
28. [database_config](modules/database_config.md)
29. [config](modules/config.md)
30. [authority](modules/authority.md)
31. [database_migration_manifest](modules/database_migration_manifest.md)
32. [database_migration_cutover](modules/database_migration_cutover.md)
33. [cli_cutover](modules/cli_cutover.md)
34. [database_migration_closeout](modules/database_migration_closeout.md)
35. [cli_closeout](modules/cli_closeout.md)
36. [project_identity](modules/project_identity.md)
37. [allocation_identity](modules/allocation_identity.md)
38. [20260928_0001_initial_schema](modules/20260928_0001_initial_schema.md)
39. [20260930_0002_profile_capacity](modules/20260930_0002_profile_capacity.md)
40. [20260930_0003_delivery_dependencies](modules/20260930_0003_delivery_dependencies.md)
41. [20260930_0004_discussion](modules/20260930_0004_discussion.md)
42. [20261003_0005_native_connections](modules/20261003_0005_native_connections.md)
43. [20261004_0006_delivery_observations](modules/20261004_0006_delivery_observations.md)
44. [20261004_0007_execution_usage](modules/20261004_0007_execution_usage.md)
45. [20261007_0008_time_entries](modules/20261007_0008_time_entries.md)
46. [20261008_0009_project_identity](modules/20261008_0009_project_identity.md)
47. [20261009_0010_allocation_identity](modules/20261009_0010_allocation_identity.md)
48. [20261009_0011_profile_identity](modules/20261009_0011_profile_identity.md)
49. [20261111_0012_session_work_profile](modules/20261111_0012_session_work_profile.md)
50. [20261111_0013_local_comment_authors](modules/20261111_0013_local_comment_authors.md)
51. [20261115_0014_observer_sessions](modules/20261115_0014_observer_sessions.md)
52. [20261116_0015_agdash_link_provider](modules/20261116_0015_agdash_link_provider.md)
53. [20261116_0016_runtime_observations](modules/20261116_0016_runtime_observations.md)
54. [20261116_0017_run_harness_session](modules/20261116_0017_run_harness_session.md)
55. [20261120_0018_review_provenance](modules/20261120_0018_review_provenance.md)
56. [20261121_0019_execution_planning_window](modules/20261121_0019_execution_planning_window.md)
57. [20261121_0020_annual_calendar_coverage](modules/20261121_0020_annual_calendar_coverage.md)
58. [20261124_0021_maintenance_windows](modules/20261124_0021_maintenance_windows.md)
59. [20261124_0022_capacity_adjustments](modules/20261124_0022_capacity_adjustments.md)
60. [20261124_0023_task_replacements](modules/20261124_0023_task_replacements.md)
61. [20261124_0024_delivery_dependency_target_branch](modules/20261124_0024_delivery_dependency_target_branch.md)
62. [20261126_0025_catalog_local_first](modules/20261126_0025_catalog_local_first.md)
63. [20261126_0026_review_record_kind](modules/20261126_0026_review_record_kind.md)
64. [20261126_0027_task_postponements](modules/20261126_0027_task_postponements.md)
65. [20261126_0028_team_runtime_identity](modules/20261126_0028_team_runtime_identity.md)
66. [20261126_0029_catalog_effort](modules/20261126_0029_catalog_effort.md)
67. [20261127_0030_task_supersession](modules/20261127_0030_task_supersession.md)
68. [20261127_0031_routing_qualification_keys](modules/20261127_0031_routing_qualification_keys.md)
69. [20261127_0032_routing_calibration_contracts](modules/20261127_0032_routing_calibration_contracts.md)
70. [20261127_0033_project_routing_conflict_mode](modules/20261127_0033_project_routing_conflict_mode.md)
71. [query_limits](modules/query_limits.md)
72. [refusal_next_steps](modules/refusal_next_steps.md)
73. [runtime_telemetry](modules/runtime_telemetry.md)
74. [database_runtime](modules/database_runtime.md)
75. [app_maintenance](modules/app_maintenance.md)
76. [mutation_versions](modules/mutation_versions.md)
77. [schemas_agent_connect](modules/schemas_agent_connect.md)
78. [schemas_agent_planning](modules/schemas_agent_planning.md)
79. [agent_skill_bundle](modules/agent_skill_bundle.md)
80. [agent_team_setup](modules/agent_team_setup.md)
81. [schemas_autonomy](modules/schemas_autonomy.md)
82. [schemas_common](modules/schemas_common.md)
83. [schemas_delivery_dependency](modules/schemas_delivery_dependency.md)
84. [delivery_metrics](modules/delivery_metrics.md)
85. [schemas_execution_usage](modules/schemas_execution_usage.md)
86. [schemas_github](modules/schemas_github.md)
87. [import_review](modules/import_review.md)
88. [schemas_intake](modules/schemas_intake.md)
89. [schemas_label](modules/schemas_label.md)
90. [schemas_maintenance](modules/schemas_maintenance.md)
91. [manual_provenance](modules/manual_provenance.md)
92. [schemas_plan_share](modules/schemas_plan_share.md)
93. [planning_inputs](modules/planning_inputs.md)
94. [schemas_calendar](modules/schemas_calendar.md)
95. [schemas_review_evidence](modules/schemas_review_evidence.md)
96. [schemas_saved_view](modules/schemas_saved_view.md)
97. [schemas_scheduling_rules](modules/schemas_scheduling_rules.md)
98. [schemas_session](modules/schemas_session.md)
99. [snapshot](modules/snapshot.md)
100. [schemas_system_settings](modules/schemas_system_settings.md)
101. [schemas_email_settings](modules/schemas_email_settings.md)
102. [schemas_task_domain](modules/schemas_task_domain.md)
103. [schemas_task_replacement](modules/schemas_task_replacement.md)
104. [task_routing](modules/task_routing.md)
105. [schemas_task_brief](modules/schemas_task_brief.md)
106. [schemas_llm](modules/schemas_llm.md)
107. [schemas_team](modules/schemas_team.md)
108. [schemas_template](modules/schemas_template.md)
109. [schemas_time_entry](modules/schemas_time_entry.md)
110. [time_report](modules/time_report.md)
111. [schemas_work_metrics](modules/schemas_work_metrics.md)
112. [schemas_iteration](modules/schemas_iteration.md)
113. [schemas_project](modules/schemas_project.md)
114. [schemas_release](modules/schemas_release.md)
115. [security](modules/security.md)
116. [server_features](modules/server_features.md)
117. [agent_routing_policy](modules/agent_routing_policy.md)
118. [agent_routing](modules/agent_routing.md)
119. [schemas_routing_calibration](modules/schemas_routing_calibration.md)
120. [schemas_routing_qualification](modules/schemas_routing_qualification.md)
121. [agent_routing_rollout](modules/agent_routing_rollout.md)
122. [agent_skill_bundle_service](modules/agent_skill_bundle_service.md)
123. [routers_agent_connect](modules/routers_agent_connect.md)
124. [agent_team_credentials](modules/agent_team_credentials.md)
125. [bounded_scope_reads](modules/bounded_scope_reads.md)
126. [import_review_service](modules/import_review_service.md)
127. [language_service](modules/language_service.md)
128. [plan_checkpoints](modules/plan_checkpoints.md)
129. [planning_input_context](modules/planning_input_context.md)
130. [planning_issues](modules/planning_issues.md)
131. [scheduling_rules_service](modules/scheduling_rules_service.md)
132. [upgrade_service](modules/upgrade_service.md)
133. [upgrade](modules/upgrade.md)
134. [settings_read](modules/settings_read.md)
135. [routers_scheduling_rules](modules/routers_scheduling_rules.md)
136. [sql_semantics](modules/sql_semantics.md)
137. [exceptions](modules/exceptions.md)
138. [github_links](modules/github_links.md)
139. [text_similarity](modules/text_similarity.md)
140. [time](modules/time.md)
141. [observability](modules/observability.md)
142. [app_database](modules/app_database.md)
143. [models_autonomy](modules/models_autonomy.md)
144. [models_calendar](modules/models_calendar.md)
145. [models_capacity](modules/models_capacity.md)
146. [models_database_migration](modules/models_database_migration.md)
147. [models_delivery_dependency](modules/models_delivery_dependency.md)
148. [models_discussion](modules/models_discussion.md)
149. [models_execution_usage](modules/models_execution_usage.md)
150. [models_external_link](modules/models_external_link.md)
151. [models_github](modules/models_github.md)
152. [models_identity](modules/models_identity.md)
153. [models_iteration](modules/models_iteration.md)
154. [models_label](modules/models_label.md)
155. [models_maintenance](modules/models_maintenance.md)
156. [native_connection](modules/native_connection.md)
157. [models_outbound_webhook](modules/models_outbound_webhook.md)
158. [models_plan_share](modules/models_plan_share.md)
159. [models_release](modules/models_release.md)
160. [models_project](modules/models_project.md)
161. [models_request_source](modules/models_request_source.md)
162. [models_routing_calibration](modules/models_routing_calibration.md)
163. [models_routing_qualification](modules/models_routing_qualification.md)
164. [models_runtime_observation](modules/models_runtime_observation.md)
165. [models_saved_view](modules/models_saved_view.md)
166. [models_system_settings](modules/models_system_settings.md)
167. [models_task](modules/models_task.md)
168. [recovery](modules/recovery.md)
169. [models_task_brief](modules/models_task_brief.md)
170. [models_task_postponement](modules/models_task_postponement.md)
171. [models_task_replacement](modules/models_task_replacement.md)
172. [task_status_log](modules/task_status_log.md)
173. [team_member](modules/team_member.md)
174. [models_agent](modules/models_agent.md)
175. [delivery_observation](modules/delivery_observation.md)
176. [models_template](modules/models_template.md)
177. [models_time_entry](modules/models_time_entry.md)
178. [models_triage](modules/models_triage.md)
179. [user_session](modules/user_session.md)
180. [models___init__](modules/models___init__.md)
181. [catalog](modules/catalog.md)
182. [database_migration_canonical](modules/database_migration_canonical.md)
183. [source](modules/source.md)
184. [transfer](modules/transfer.md)
185. [cli_database_migration](modules/cli_database_migration.md)
186. [database_migration___init__](modules/database_migration___init__.md)
187. [migrations_env](modules/migrations_env.md)
188. [agent_profile_catalog_service](modules/agent_profile_catalog_service.md)
189. [calendar_rules](modules/calendar_rules.md)
190. [calendar_service](modules/calendar_service.md)
191. [calendars](modules/calendars.md)
192. [capacity_adjustments](modules/capacity_adjustments.md)
193. [capacity_service](modules/capacity_service.md)
194. [routers_capacity](modules/routers_capacity.md)
195. [delivery_dependency_service](modules/delivery_dependency_service.md)
196. [delivery_metrics_service](modules/delivery_metrics_service.md)
197. [dependency_order](modules/dependency_order.md)
198. [discussion_service](modules/discussion_service.md)
199. [execution_planning_window](modules/execution_planning_window.md)
200. [allocation_removal](modules/allocation_removal.md)
201. [identity_service](modules/identity_service.md)
202. [import_planning_service](modules/import_planning_service.md)
203. [iteration_date_move](modules/iteration_date_move.md)
204. [iteration_service](modules/iteration_service.md)
205. [iterations](modules/iterations.md)
206. [label_service](modules/label_service.md)
207. [labels](modules/labels.md)
208. [manual_provenance_service](modules/manual_provenance_service.md)
209. [native_session_service](modules/native_session_service.md)
210. [saved_view_service](modules/saved_view_service.md)
211. [session_service](modules/session_service.md)
212. [http_authority](modules/http_authority.md)
213. [routers_identity](modules/routers_identity.md)
214. [saved_views](modules/saved_views.md)
215. [routers_session](modules/routers_session.md)
216. [task_brief_service](modules/task_brief_service.md)
217. [task_context_revision_service](modules/task_context_revision_service.md)
218. [task_display_state](modules/task_display_state.md)
219. [task_domain_service](modules/task_domain_service.md)
220. [task_hierarchy_service](modules/task_hierarchy_service.md)
221. [task_postponement_service](modules/task_postponement_service.md)
222. [task_reactivation_service](modules/task_reactivation_service.md)
223. [task_recovery_service](modules/task_recovery_service.md)
224. [task_replacement_service](modules/task_replacement_service.md)
225. [task_routing_service](modules/task_routing_service.md)
226. [task_timeline_service](modules/task_timeline_service.md)
227. [team_service](modules/team_service.md)
228. [routers_team](modules/routers_team.md)
229. [assignee_recommendation_service](modules/assignee_recommendation_service.md)
230. [snapshot_service](modules/snapshot_service.md)
231. [plan_share_service](modules/plan_share_service.md)
232. [plan_shares](modules/plan_shares.md)
233. [template_service](modules/template_service.md)
234. [templates](modules/templates.md)
235. [time_entry_service](modules/time_entry_service.md)
236. [time_report_service](modules/time_report_service.md)
237. [services_work_metrics](modules/services_work_metrics.md)
238. [capacity_transfers](modules/capacity_transfers.md)
239. [import_parser](modules/import_parser.md)
240. [url_policy](modules/url_policy.md)
241. [schemas_external_link](modules/schemas_external_link.md)
242. [schemas_outbound_webhook](modules/schemas_outbound_webhook.md)
243. [schemas_request_source](modules/schemas_request_source.md)
244. [review_provenance](modules/review_provenance.md)
245. [system_settings_service](modules/system_settings_service.md)
246. [routers_system_settings](modules/routers_system_settings.md)
247. [email_settings_service](modules/email_settings_service.md)
248. [routers_email_settings](modules/routers_email_settings.md)
249. [notification_service](modules/notification_service.md)
250. [outbound_webhook_service](modules/outbound_webhook_service.md)
251. [worker](modules/worker.md)
252. [outbound_webhooks](modules/outbound_webhooks.md)
253. [external_link_service](modules/external_link_service.md)
254. [github_status_service](modules/github_status_service.md)
255. [github_reconciliation_service](modules/github_reconciliation_service.md)
256. [request_source_service](modules/request_source_service.md)
257. [request_sources](modules/request_sources.md)
258. [project_service](modules/project_service.md)
259. [task_status_service](modules/task_status_service.md)
260. [source_link_policy](modules/source_link_policy.md)
261. [schemas_task](modules/schemas_task.md)
262. [schemas_gantt](modules/schemas_gantt.md)
263. [schemas_task_postponement](modules/schemas_task_postponement.md)
264. [task_detail](modules/task_detail.md)
265. [schemas_triage](modules/schemas_triage.md)
266. [schemas___init__](modules/schemas___init__.md)
267. [schemas_agent](modules/schemas_agent.md)
268. [iteration_publish](modules/iteration_publish.md)
269. [agent_run_read](modules/agent_run_read.md)
270. [schemas_runtime_observation](modules/schemas_runtime_observation.md)
271. [agent_readiness](modules/agent_readiness.md)
272. [llm_service](modules/llm_service.md)
273. [runtime_observation_service](modules/runtime_observation_service.md)
274. [task_detail_service](modules/task_detail_service.md)
275. [task_import_service](modules/task_import_service.md)
276. [task_service](modules/task_service.md)
277. [export](modules/export.md)
278. [snapshots](modules/snapshots.md)
279. [agent_routing_observability](modules/agent_routing_observability.md)
280. [agent_service](modules/agent_service.md)
281. [agent_skill_bundles](modules/agent_skill_bundles.md)
282. [agent_model_catalog_service](modules/agent_model_catalog_service.md)
283. [agent_routing_service](modules/agent_routing_service.md)
284. [agent_team_setup_service](modules/agent_team_setup_service.md)
285. [autonomy_work_package_service](modules/autonomy_work_package_service.md)
286. [backlog_snapshot_service](modules/backlog_snapshot_service.md)
287. [execution_reconciliation](modules/execution_reconciliation.md)
288. [execution_usage_service](modules/execution_usage_service.md)
289. [routers_task_domain](modules/routers_task_domain.md)
290. [delivery_dependencies](modules/delivery_dependencies.md)
291. [routers_discussion](modules/routers_discussion.md)
292. [time_entries](modules/time_entries.md)
293. [agent_run_read_service](modules/agent_run_read_service.md)
294. [github_status_automation_service](modules/github_status_automation_service.md)
295. [hierarchy_repair_service](modules/hierarchy_repair_service.md)
296. [maintenance_window_service](modules/maintenance_window_service.md)
297. [maintenance_windows](modules/maintenance_windows.md)
298. [release_service](modules/release_service.md)
299. [projects](modules/projects.md)
300. [services_review_evidence](modules/services_review_evidence.md)
301. [routing_qualification_key_service](modules/routing_qualification_key_service.md)
302. [routing_calibration_contract_service](modules/routing_calibration_contract_service.md)
303. [scheduler_service](modules/scheduler_service.md)
304. [routers_gantt](modules/routers_gantt.md)
305. [routers_llm](modules/routers_llm.md)
306. [agent_planning_service](modules/agent_planning_service.md)
307. [planning_window_reconciliation](modules/planning_window_reconciliation.md)
308. [retained_planning_output](modules/retained_planning_output.md)
309. [task_bulk_operation_service](modules/task_bulk_operation_service.md)
310. [tasks](modules/tasks.md)
311. [triage_service](modules/triage_service.md)
312. [routers_triage](modules/routers_triage.md)
313. [agent_work_service](modules/agent_work_service.md)
314. [mcp_agent_tools](modules/mcp_agent_tools.md)
315. [mcp_server](modules/mcp_server.md)
316. [routers_agent](modules/routers_agent.md)
317. [routers_agent_planning](modules/routers_agent_planning.md)
318. [agent_catalog](modules/agent_catalog.md)
319. [github_webhook_service](modules/github_webhook_service.md)
320. [routers_github](modules/routers_github.md)
321. [web_intake_service](modules/web_intake_service.md)
322. [routers_intake](modules/routers_intake.md)
323. [app_main](modules/app_main.md)
324. [routers___init__](modules/routers___init__.md)
325. [test_autonomy_foundation](modules/test_autonomy_foundation.md)
326. [test_autonomy_migrations](modules/test_autonomy_migrations.md)
327. [test_server_acceptance](modules/test_server_acceptance.md)
328. [test_acceptance_artifacts](modules/test_acceptance_artifacts.md)
329. [test_work_package_service](modules/test_work_package_service.md)
330. [test_database_configuration](modules/test_database_configuration.md)
331. [test_deployment_topology](modules/test_deployment_topology.md)
332. [test_observability](modules/test_observability.md)
333. [test_postgresql_documentation](modules/test_postgresql_documentation.md)
334. [test_query_boundaries](modules/test_query_boundaries.md)
335. [test_runtime_policy](modules/test_runtime_policy.md)
336. [test_schema_behavior](modules/test_schema_behavior.md)
337. [test_wal_archive_retention](modules/test_wal_archive_retention.md)
338. [test_cutover_evidence](modules/test_cutover_evidence.md)
339. [test_documentation_boundary](modules/test_documentation_boundary.md)
340. [test_postgresql_closeout](modules/test_postgresql_closeout.md)
341. [test_postgresql_transfer](modules/test_postgresql_transfer.md)
342. [test_source_preflight](modules/test_source_preflight.md)
343. [test_transfer_catalog](modules/test_transfer_catalog.md)
344. [postgresql_migrations_env](modules/postgresql_migrations_env.md)
345. [0001_wave0_probe](modules/0001_wave0_probe.md)
346. [test_allocation_identity](modules/test_allocation_identity.md)
347. [test_annual_calendar_migration](modules/test_annual_calendar_migration.md)
348. [test_capacity_adjustment_migration](modules/test_capacity_adjustment_migration.md)
349. [test_catalog_effort_migration](modules/test_catalog_effort_migration.md)
350. [test_delivery_target_branch_migration](modules/test_delivery_target_branch_migration.md)
351. [test_initial_schema](modules/test_initial_schema.md)
352. [test_profile_identity](modules/test_profile_identity.md)
353. [test_project_routing_conflict_mode_migration](modules/test_project_routing_conflict_mode_migration.md)
354. [test_review_record_kind_migration](modules/test_review_record_kind_migration.md)
355. [test_routing_calibration_contracts_migration](modules/test_routing_calibration_contracts_migration.md)
356. [test_routing_qualification_keys_migration](modules/test_routing_qualification_keys_migration.md)
357. [test_runtime_identity_migration](modules/test_runtime_identity_migration.md)
358. [test_task_postponement_migration](modules/test_task_postponement_migration.md)
359. [test_task_replacement_migration](modules/test_task_replacement_migration.md)
360. [test_task_supersession_migration](modules/test_task_supersession_migration.md)
361. [test_android_cleanup](modules/test_android_cleanup.md)
362. [test_load_seed_postgresql](modules/test_load_seed_postgresql.md)
363. [test_load_tooling](modules/test_load_tooling.md)
364. [test_local_baseline](modules/test_local_baseline.md)
365. [test_routing_evidence](modules/test_routing_evidence.md)
366. [support_database](modules/support_database.md)
367. [delivery](modules/delivery.md)
368. [factories](modules/factories.md)
369. [faults](modules/faults.md)
370. [runtime_peer](modules/runtime_peer.md)
371. [schema](modules/schema.md)
372. [support___init__](modules/support___init__.md)
373. [conftest](modules/conftest.md)
374. [test_github_closure_concurrency](modules/test_github_closure_concurrency.md)
375. [test_postgresql_concurrency](modules/test_postgresql_concurrency.md)
376. [test_postgresql_migrations](modules/test_postgresql_migrations.md)
377. [test_project_identity](modules/test_project_identity.md)
378. [test_project_identity_scope](modules/test_project_identity_scope.md)
379. [test_populated_history_migration](modules/test_populated_history_migration.md)
380. [test_sqlite_migrations](modules/test_sqlite_migrations.md)
381. [test_upgrade_current_database_history](modules/test_upgrade_current_database_history.md)
382. [transactions](modules/transactions.md)
383. [test_agent_blocker_reason](modules/test_agent_blocker_reason.md)
384. [test_agent_key_delivery](modules/test_agent_key_delivery.md)
385. [test_agent_model_catalog_api](modules/test_agent_model_catalog_api.md)
386. [test_agent_routing_contract](modules/test_agent_routing_contract.md)
387. [test_agent_routing_data](modules/test_agent_routing_data.md)
388. [test_agent_routing_harness](modules/test_agent_routing_harness.md)
389. [test_agent_routing_history_surfaces](modules/test_agent_routing_history_surfaces.md)
390. [test_agent_routing_migrations](modules/test_agent_routing_migrations.md)
391. [test_agent_routing_observability](modules/test_agent_routing_observability.md)
392. [test_agent_routing_rollout](modules/test_agent_routing_rollout.md)
393. [test_agent_routing_service](modules/test_agent_routing_service.md)
394. [test_agent_routing_wave3_contract](modules/test_agent_routing_wave3_contract.md)
395. [test_agent_routing_wave6_qualification](modules/test_agent_routing_wave6_qualification.md)
396. [test_agent_run_trust_compatibility](modules/test_agent_run_trust_compatibility.md)
397. [test_agent_skill_routing_guidance](modules/test_agent_skill_routing_guidance.md)
398. [test_agent_team_catalog](modules/test_agent_team_catalog.md)
399. [test_agent_team_setup_cli](modules/test_agent_team_setup_cli.md)
400. [test_agent_work_routing_lineage](modules/test_agent_work_routing_lineage.md)
401. [test_authority_migrations](modules/test_authority_migrations.md)
402. [test_capacity_contract](modules/test_capacity_contract.md)
403. [test_client_contract](modules/test_client_contract.md)
404. [test_database_harness](modules/test_database_harness.md)
405. [test_delivery_scenarios](modules/test_delivery_scenarios.md)
406. [test_agent_runtime_recovery](modules/test_agent_runtime_recovery.md)
407. [test_agent_discovery_report](modules/test_agent_discovery_report.md)
408. [test_agent_team_setup](modules/test_agent_team_setup.md)
409. [test_agent_team_setup_qualification](modules/test_agent_team_setup_qualification.md)
410. [test_agent_team_setup_stored_contract](modules/test_agent_team_setup_stored_contract.md)
411. [test_agent_team_runtime_identity](modules/test_agent_team_runtime_identity.md)
412. [test_analytics_scopes](modules/test_analytics_scopes.md)
413. [test_criterion_evidence_contract](modules/test_criterion_evidence_contract.md)
414. [test_delivery_dependencies](modules/test_delivery_dependencies.md)
415. [test_dependency_date_cascade](modules/test_dependency_date_cascade.md)
416. [test_deployment_configuration](modules/test_deployment_configuration.md)
417. [test_deployment_record](modules/test_deployment_record.md)
418. [test_effective_deferral](modules/test_effective_deferral.md)
419. [test_execution_usage](modules/test_execution_usage.md)
420. [test_execution_working_dates](modules/test_execution_working_dates.md)
421. [test_gantt_iteration_project](modules/test_gantt_iteration_project.md)
422. [test_github_reconciliation](modules/test_github_reconciliation.md)
423. [test_delivery_merge_prerequisites](modules/test_delivery_merge_prerequisites.md)
424. [test_harness_session_metadata](modules/test_harness_session_metadata.md)
425. [test_intake_source_link](modules/test_intake_source_link.md)
426. [test_iteration_publish](modules/test_iteration_publish.md)
427. [test_managed_authority](modules/test_managed_authority.md)
428. [test_allocation_recovery](modules/test_allocation_recovery.md)
429. [test_assignment_paging](modules/test_assignment_paging.md)
430. [test_bounded_task_policy](modules/test_bounded_task_policy.md)
431. [test_delivery_prerequisite_tools](modules/test_delivery_prerequisite_tools.md)
432. [test_identity_lifecycle](modules/test_identity_lifecycle.md)
433. [test_managed_worker_discovery](modules/test_managed_worker_discovery.md)
434. [test_mcp_proxy_host_header](modules/test_mcp_proxy_host_header.md)
435. [test_mcp_tool_annotations](modules/test_mcp_tool_annotations.md)
436. [test_metric_matches](modules/test_metric_matches.md)
437. [test_mobile_contract](modules/test_mobile_contract.md)
438. [test_mutation_versions](modules/test_mutation_versions.md)
439. [test_native_connections](modules/test_native_connections.md)
440. [test_observer_sessions](modules/test_observer_sessions.md)
441. [test_agdash_link_provider](modules/test_agdash_link_provider.md)
442. [test_owner_override_acceptance](modules/test_owner_override_acceptance.md)
443. [test_person_assignment_reads](modules/test_person_assignment_reads.md)
444. [test_person_run_reads](modules/test_person_run_reads.md)
445. [test_pipeline_active_outside_run](modules/test_pipeline_active_outside_run.md)
446. [test_plan_checkpoints](modules/test_plan_checkpoints.md)
447. [test_plan_import_dry_run](modules/test_plan_import_dry_run.md)
448. [test_plan_shares](modules/test_plan_shares.md)
449. [test_planning_input_context](modules/test_planning_input_context.md)
450. [test_planning_issues](modules/test_planning_issues.md)
451. [test_postgresql_lifecycle](modules/test_postgresql_lifecycle.md)
452. [test_postponed_out_of_scheduling](modules/test_postponed_out_of_scheduling.md)
453. [test_postponement_agent_tools](modules/test_postponement_agent_tools.md)
454. [test_process_roles](modules/test_process_roles.md)
455. [test_profile_capacity](modules/test_profile_capacity.md)
456. [test_annual_calendar_coverage](modules/test_annual_calendar_coverage.md)
457. [test_planning_read_models](modules/test_planning_read_models.md)
458. [test_profile_capacity_migrations](modules/test_profile_capacity_migrations.md)
459. [test_profile_seed_key_binding](modules/test_profile_seed_key_binding.md)
460. [test_project_review_policy](modules/test_project_review_policy.md)
461. [test_project_working_timezone](modules/test_project_working_timezone.md)
462. [test_readiness_detail](modules/test_readiness_detail.md)
463. [test_refusal_next_steps](modules/test_refusal_next_steps.md)
464. [test_rehearsal_ownership](modules/test_rehearsal_ownership.md)
465. [test_routing_calibration_contracts](modules/test_routing_calibration_contracts.md)
466. [test_routing_qualification_keys](modules/test_routing_qualification_keys.md)
467. [test_run_detail_execution_provenance](modules/test_run_detail_execution_provenance.md)
468. [test_runtime_boundaries](modules/test_runtime_boundaries.md)
469. [test_runtime_mutation_policy](modules/test_runtime_mutation_policy.md)
470. [test_runtime_observations](modules/test_runtime_observations.md)
471. [test_saved_dependency_order](modules/test_saved_dependency_order.md)
472. [test_saved_view_service](modules/test_saved_view_service.md)
473. [test_schedule_follows_actual_dates](modules/test_schedule_follows_actual_dates.md)
474. [test_maintenance_window](modules/test_maintenance_window.md)
475. [test_scheduler_dependencies](modules/test_scheduler_dependencies.md)
476. [test_schedule_working_date](modules/test_schedule_working_date.md)
477. [test_scheduler_free_days](modules/test_scheduler_free_days.md)
478. [test_server_features](modules/test_server_features.md)
479. [test_settings_read_access](modules/test_settings_read_access.md)
480. [test_shared_member_revisions](modules/test_shared_member_revisions.md)
481. [test_shared_profile_revisions](modules/test_shared_profile_revisions.md)
482. [test_strict_caller_matrix](modules/test_strict_caller_matrix.md)
483. [test_task_domain](modules/test_task_domain.md)
484. [test_acceptance_attribution](modules/test_acceptance_attribution.md)
485. [test_delivery_metrics](modules/test_delivery_metrics.md)
486. [test_human_work_queries](modules/test_human_work_queries.md)
487. [test_task_discussion](modules/test_task_discussion.md)
488. [test_task_domain_integrity](modules/test_task_domain_integrity.md)
489. [test_task_domain_migrations](modules/test_task_domain_migrations.md)
490. [test_task_pagination](modules/test_task_pagination.md)
491. [test_task_postponement](modules/test_task_postponement.md)
492. [test_task_reactivation](modules/test_task_reactivation.md)
493. [test_task_routing_consistency](modules/test_task_routing_consistency.md)
494. [test_task_supersession](modules/test_task_supersession.md)
495. [test_team_member_agent_connected](modules/test_team_member_agent_connected.md)
496. [test_task_assignee_kind](modules/test_task_assignee_kind.md)
497. [test_team_pm_dispatch](modules/test_team_pm_dispatch.md)
498. [test_review_provenance](modules/test_review_provenance.md)
499. [test_capacity_adjustments](modules/test_capacity_adjustments.md)
500. [test_capacity_transfers](modules/test_capacity_transfers.md)
501. [test_iteration_date_move](modules/test_iteration_date_move.md)
502. [test_scoped_review_evidence](modules/test_scoped_review_evidence.md)
503. [test_routing_preview_focus](modules/test_routing_preview_focus.md)
504. [test_routing_preview_size](modules/test_routing_preview_size.md)
505. [test_routing_preview_team_scope](modules/test_routing_preview_team_scope.md)
506. [test_team_pm_recovery](modules/test_team_pm_recovery.md)
507. [test_execution_reconciliation](modules/test_execution_reconciliation.md)
508. [test_review_provenance_transports](modules/test_review_provenance_transports.md)
509. [test_execution_planning_window](modules/test_execution_planning_window.md)
510. [test_annual_calendar_work_control](modules/test_annual_calendar_work_control.md)
511. [test_manual_provenance_record](modules/test_manual_provenance_record.md)
512. [test_manual_review_provenance](modules/test_manual_review_provenance.md)
513. [test_planning_only_edit_fence](modules/test_planning_only_edit_fence.md)
514. [test_planning_window_digest_validation](modules/test_planning_window_digest_validation.md)
515. [test_pm_forecast_calendar](modules/test_pm_forecast_calendar.md)
516. [test_shadow_review_independence](modules/test_shadow_review_independence.md)
517. [test_supervised_shadow_rework](modules/test_supervised_shadow_rework.md)
518. [test_task_replacement](modules/test_task_replacement.md)
519. [test_replacement_carried_provenance](modules/test_replacement_carried_provenance.md)
520. [test_team_topology_read](modules/test_team_topology_read.md)
521. [test_terminal_task_states](modules/test_terminal_task_states.md)
522. [test_time_entries](modules/test_time_entries.md)
523. [test_time_reports](modules/test_time_reports.md)
524. [test_unscheduled_tasks](modules/test_unscheduled_tasks.md)
525. [test_unused_allocation](modules/test_unused_allocation.md)
526. [test_verification_preview_history](modules/test_verification_preview_history.md)
527. [test_verifier_presence](modules/test_verifier_presence.md)
528. [test_work_correctness](modules/test_work_correctness.md)
529. [test_work_delivery_links](modules/test_work_delivery_links.md)
530. [test_workflow_vocabulary](modules/test_workflow_vocabulary.md)
531. [single-page-toolbar](modules/single-page-toolbar.md)
532. [eslint.config](modules/eslint.config.md)
533. [check-bundle-budget](modules/check-bundle-budget.md)
534. [check-query-feedback](modules/check-query-feedback.md)
535. [check-tailwind-classes](modules/check-tailwind-classes.md)
536. [check-task-selection-layout](modules/check-task-selection-layout.md)
537. [find-unread-i18n-keys](modules/find-unread-i18n-keys.md)
538. [find-unused-exports](modules/find-unused-exports.md)
539. [Checkbox](modules/Checkbox.md)
540. [CollapsibleSection](modules/CollapsibleSection.md)
541. [DisabledReason](modules/DisabledReason.md)
542. [Input](modules/Input.md)
543. [Input.test](modules/Input.test.md)
544. [Select](modules/Select.md)
545. [Textarea](modules/Textarea.md)
546. [buttonStyles](modules/buttonStyles.md)
547. [Button](modules/Button.md)
548. [Button.test](modules/Button.test.md)
549. [ButtonLink](modules/ButtonLink.md)
550. [ButtonLink.test](modules/ButtonLink.test.md)
551. [dialogLayer](modules/dialogLayer.md)
552. [FullscreenWorkspace](modules/FullscreenWorkspace.md)
553. [Modal](modules/Modal.md)
554. [ConfirmDialog](modules/ConfirmDialog.md)
555. [formControlLabels.test](modules/formControlLabels.test.md)
556. [iconButtonTooltips.test](modules/iconButtonTooltips.test.md)
557. [leaveGuardBypass](modules/leaveGuardBypass.md)
558. [UnsavedLeaveGuard](modules/UnsavedLeaveGuard.md)
559. [useConfirmDialog](modules/useConfirmDialog.md)
560. [LiveWindowStatus](modules/LiveWindowStatus.md)
561. [WorkFreshness](modules/WorkFreshness.md)
562. [toast](modules/toast.md)
563. [ToastProvider](modules/ToastProvider.md)
564. [ToastProvider.test](modules/ToastProvider.test.md)
565. [unscheduledReason](modules/unscheduledReason.md)
566. [UnscheduledTasks](modules/UnscheduledTasks.md)
567. [AnnualCalendarFields](modules/AnnualCalendarFields.md)
568. [LabelChip](modules/LabelChip.md)
569. [BrandMark](modules/BrandMark.md)
570. [ScopePicker](modules/ScopePicker.md)
571. [commandMenuEvents](modules/commandMenuEvents.md)
572. [setupGuideEvents](modules/setupGuideEvents.md)
573. [ProjectIterationsTab](modules/ProjectIterationsTab.md)
574. [projectPortfolio](modules/projectPortfolio.md)
575. [AccessKeysSummary](modules/AccessKeysSummary.md)
576. [AgentTeamManifestPreview](modules/AgentTeamManifestPreview.md)
577. [ConstraintsPanel](modules/ConstraintsPanel.md)
578. [SettingsGoalHelpContent](modules/SettingsGoalHelpContent.md)
579. [SettingsUnsavedBar](modules/SettingsUnsavedBar.md)
580. [WithheldValuesNote](modules/WithheldValuesNote.md)
581. [protectedQueryKeys](modules/protectedQueryKeys.md)
582. [settingsFieldLabels](modules/settingsFieldLabels.md)
583. [sharedUnlock](modules/sharedUnlock.md)
584. [ReadOnlyFieldset](modules/ReadOnlyFieldset.md)
585. [AssigneeSelect](modules/AssigneeSelect.md)
586. [claimTime](modules/claimTime.md)
587. [RefusalNextStepNote](modules/RefusalNextStepNote.md)
588. [SortableTaskItem](modules/SortableTaskItem.md)
589. [TaskCreateSections](modules/TaskCreateSections.md)
590. [TaskViewOptions](modules/TaskViewOptions.md)
591. [taskDraftStorage](modules/taskDraftStorage.md)
592. [taskDraftStorage.test](modules/taskDraftStorage.test.md)
593. [taskRowValues](modules/taskRowValues.md)
594. [taskViewSession](modules/taskViewSession.md)
595. [useDraftDismissal](modules/useDraftDismissal.md)
596. [DraftDismissalDialog](modules/DraftDismissalDialog.md)
597. [useDraftDismissal.test](modules/useDraftDismissal.test.md)
598. [useTaskSelection](modules/useTaskSelection.md)
599. [ModelBindings](modules/ModelBindings.md)
600. [directoryModel](modules/directoryModel.md)
601. [directoryModel.test](modules/directoryModel.test.md)
602. [FilterBar](modules/FilterBar.md)
603. [InlineEmptyState](modules/InlineEmptyState.md)
604. [MasterProgress](modules/MasterProgress.md)
605. [MasterProgress.test](modules/MasterProgress.test.md)
606. [OverflowMenu](modules/OverflowMenu.md)
607. [PageLayout](modules/PageLayout.md)
608. [PageToolbar.layout.test](modules/PageToolbar.layout.test.md)
609. [PageToolbar](modules/PageToolbar.md)
610. [PageToolbar.test](modules/PageToolbar.test.md)
611. [SectionCard](modules/SectionCard.md)
612. [SegmentedControl](modules/SegmentedControl.md)
613. [Select.test](modules/Select.test.md)
614. [SlideOverDrawer](modules/SlideOverDrawer.md)
615. [StickyRail](modules/StickyRail.md)
616. [ViewSwitch](modules/ViewSwitch.md)
617. [index](modules/index.md)
618. [tone](modules/tone.md)
619. [projectStatusStyles](modules/projectStatusStyles.md)
620. [projectStatusStyles.test](modules/projectStatusStyles.test.md)
621. [Pill](modules/Pill.md)
622. [StatusSegmentStrip](modules/StatusSegmentStrip.md)
623. [tone.test](modules/tone.test.md)
624. [agentDispatch](modules/agentDispatch.md)
625. [taskRowParts](modules/taskRowParts.md)
626. [agentTeamSetup_manifest](modules/agentTeamSetup_manifest.md)
627. [connectAgent](modules/connectAgent.md)
628. [manifestLocations](modules/manifestLocations.md)
629. [manifestLocations.test](modules/manifestLocations.test.md)
630. [agentTeamSetup_masters](modules/agentTeamSetup_masters.md)
631. [AgentTeamStepList](modules/AgentTeamStepList.md)
632. [agentTeamSetup_masters.test](modules/agentTeamSetup_masters.test.md)
633. [statusScopes](modules/statusScopes.md)
634. [statusScopes.test](modules/statusScopes.test.md)
635. [firstRunSteps](modules/firstRunSteps.md)
636. [getStartedVisibility](modules/getStartedVisibility.md)
637. [sampleProject.fixture](modules/sampleProject.fixture.md)
638. [sampleProjectStore](modules/sampleProjectStore.md)
639. [setupReturn](modules/setupReturn.md)
640. [accountMenuRow](modules/accountMenuRow.md)
641. [credentialRemount](modules/credentialRemount.md)
642. [identityContext](modules/identityContext.md)
643. [useProjectEditAccess](modules/useProjectEditAccess.md)
644. [mutationFeedback](modules/mutationFeedback.md)
645. [overviewTaskThread](modules/overviewTaskThread.md)
646. [planningMasters_masters](modules/planningMasters_masters.md)
647. [planningMasters_masters.test](modules/planningMasters_masters.test.md)
648. [planningReturn](modules/planningReturn.md)
649. [planCheckpoints](modules/planCheckpoints.md)
650. [planCheckpoints.test](modules/planCheckpoints.test.md)
651. [planningTaskIssues](modules/planningTaskIssues.md)
652. [atRiskReasons](modules/atRiskReasons.md)
653. [AtRiskTaskReasons](modules/AtRiskTaskReasons.md)
654. [planningTaskIssues.test](modules/planningTaskIssues.test.md)
655. [scheduleEvidence](modules/scheduleEvidence.md)
656. [useIterationPanels](modules/useIterationPanels.md)
657. [scopeStore](modules/scopeStore.md)
658. [taskTransitions](modules/taskTransitions.md)
659. [taskTransitions.test](modules/taskTransitions.test.md)
660. [useLiveWindow](modules/useLiveWindow.md)
661. [workQueryFreshness](modules/workQueryFreshness.md)
662. [WorkRefreshStatus](modules/WorkRefreshStatus.md)
663. [workQueryFreshness.test](modules/workQueryFreshness.test.md)
664. [agentTeamSetup.ru](modules/agentTeamSetup.ru.md)
665. [emptyStates](modules/emptyStates.md)
666. [emptyStates.test](modules/emptyStates.test.md)
667. [firstRun](modules/firstRun.md)
668. [landing.en](modules/landing.en.md)
669. [landing.ru](modules/landing.ru.md)
670. [literals.ru](modules/literals.ru.md)
671. [pagination](modules/pagination.md)
672. [plan.ru](modules/plan.ru.md)
673. [planSchedule](modules/planSchedule.md)
674. [planWork](modules/planWork.md)
675. [planningInputMessages](modules/planningInputMessages.md)
676. [surfaces.ru](modules/surfaces.ru.md)
677. [teamwork.en](modules/teamwork.en.md)
678. [teamwork.ru](modules/teamwork.ru.md)
679. [timeEntries](modules/timeEntries.md)
680. [resources.en](modules/resources.en.md)
681. [agentDispatch.test](modules/agentDispatch.test.md)
682. [englishNames.test](modules/englishNames.test.md)
683. [i18n](modules/i18n.md)
684. [settingsFieldLabels.test](modules/settingsFieldLabels.test.md)
685. [TaskAgentReadinessBadge](modules/TaskAgentReadinessBadge.md)
686. [TaskAgentReadinessBadge.test](modules/TaskAgentReadinessBadge.test.md)
687. [triageUtils](modules/triageUtils.md)
688. [StatusPill](modules/StatusPill.md)
689. [TriageToolbar](modules/TriageToolbar.md)
690. [dateLocale](modules/dateLocale.md)
691. [InteractiveCalendar](modules/InteractiveCalendar.md)
692. [formatsAndWording.test](modules/formatsAndWording.test.md)
693. [planWork.test](modules/planWork.test.md)
694. [resources.ru](modules/resources.ru.md)
695. [i18n.test](modules/i18n.test.md)
696. [russianNames.test](modules/russianNames.test.md)
697. [schedulingDisplay](modules/schedulingDisplay.md)
698. [seedDisplay](modules/seedDisplay.md)
699. [SavedViewsControl](modules/SavedViewsControl.md)
700. [seedDisplay.test](modules/seedDisplay.test.md)
701. [workflowVocabulary.test](modules/workflowVocabulary.test.md)
702. [destinations](modules/destinations.md)
703. [legacyPaths](modules/legacyPaths.md)
704. [LegacyRedirect](modules/LegacyRedirect.md)
705. [CalendarRedirect.test](modules/CalendarRedirect.test.md)
706. [LegacyRedirect.test](modules/LegacyRedirect.test.md)
707. [legacyPaths.check.test](modules/legacyPaths.check.test.md)
708. [routeModules](modules/routeModules.md)
709. [DocumentMetadata](modules/DocumentMetadata.md)
710. [destinations.test](modules/destinations.test.md)
711. [helpContexts](modules/helpContexts.md)
712. [helpContexts.test](modules/helpContexts.test.md)
713. [scopeParams](modules/scopeParams.md)
714. [namedIteration](modules/namedIteration.md)
715. [namedIteration.test](modules/namedIteration.test.md)
716. [workScope](modules/workScope.md)
717. [useScopeLink](modules/useScopeLink.md)
718. [Breadcrumbs](modules/Breadcrumbs.md)
719. [RouteErrorBoundary](modules/RouteErrorBoundary.md)
720. [OverviewTaskReturnBar](modules/OverviewTaskReturnBar.md)
721. [PlanReturnBar](modules/PlanReturnBar.md)
722. [PlanningWorkbenchFrame](modules/PlanningWorkbenchFrame.md)
723. [PlanningWorkflowHelpContent](modules/PlanningWorkflowHelpContent.md)
724. [TaskWorkflowHelpContent](modules/TaskWorkflowHelpContent.md)
725. [SetupReturnBar](modules/SetupReturnBar.md)
726. [useScopeLink.test](modules/useScopeLink.test.md)
727. [workScope.test](modules/workScope.test.md)
728. [scopeParams.check.test](modules/scopeParams.check.test.md)
729. [workspaces](modules/workspaces.md)
730. [workspaces.test](modules/workspaces.test.md)
731. [LandingPage](modules/LandingPage.md)
732. [NotFoundPage](modules/NotFoundPage.md)
733. [healthService](modules/healthService.md)
734. [SystemHealthPanel](modules/SystemHealthPanel.md)
735. [iterationStore](modules/iterationStore.md)
736. [iterationStore.test](modules/iterationStore.test.md)
737. [themeStore](modules/themeStore.md)
738. [BareLayout](modules/BareLayout.md)
739. [colorRoles.test](modules/colorRoles.test.md)
740. [planning-masters.test](modules/planning-masters.test.md)
741. [accessibilityInvariants](modules/accessibilityInvariants.md)
742. [modelAwareRouting](modules/modelAwareRouting.md)
743. [taskDetail](modules/taskDetail.md)
744. [lintRules.test](modules/lintRules.test.md)
745. [pageChrome](modules/pageChrome.md)
746. [renderWithProviders](modules/renderWithProviders.md)
747. [WorkRefreshStatus.test](modules/WorkRefreshStatus.test.md)
748. [UnscheduledTasks.test](modules/UnscheduledTasks.test.md)
749. [BareLayout.test](modules/BareLayout.test.md)
750. [PlanReturnBar.test](modules/PlanReturnBar.test.md)
751. [PlanningWorkbenchFrame.test](modules/PlanningWorkbenchFrame.test.md)
752. [SettingsAccessAndAbout.test](modules/SettingsAccessAndAbout.test.md)
753. [FilterBar.test](modules/FilterBar.test.md)
754. [OverflowMenu.test](modules/OverflowMenu.test.md)
755. [PageLayout.test](modules/PageLayout.test.md)
756. [ViewSwitch.test](modules/ViewSwitch.test.md)
757. [LandingPage.test](modules/LandingPage.test.md)
758. [renderWithProviders.test](modules/renderWithProviders.test.md)
759. [routeRegistry](modules/routeRegistry.md)
760. [setup](modules/setup.md)
761. [types_agent](modules/types_agent.md)
762. [analyticsScope](modules/analyticsScope.md)
763. [types_calendar](modules/types_calendar.md)
764. [deliveryMetrics](modules/deliveryMetrics.md)
765. [emailSettings](modules/emailSettings.md)
766. [executionUsage](modules/executionUsage.md)
767. [types_gantt](modules/types_gantt.md)
768. [types_github](modules/types_github.md)
769. [types_iteration](modules/types_iteration.md)
770. [types_label](modules/types_label.md)
771. [outboundWebhook](modules/outboundWebhook.md)
772. [types_project](modules/types_project.md)
773. [types_release](modules/types_release.md)
774. [requestSource](modules/requestSource.md)
775. [savedView](modules/savedView.md)
776. [schedulingRules](modules/schedulingRules.md)
777. [EffortModifierCard](modules/EffortModifierCard.md)
778. [EffortModifierCard.test](modules/EffortModifierCard.test.md)
779. [SchedulingPassCard](modules/SchedulingPassCard.md)
780. [schedulingSearchLabels.test](modules/schedulingSearchLabels.test.md)
781. [systemSettings](modules/systemSettings.md)
782. [types_task](modules/types_task.md)
783. [types_team](modules/types_team.md)
784. [types_template](modules/types_template.md)
785. [types_triage](modules/types_triage.md)
786. [workMetrics](modules/workMetrics.md)
787. [agentAccess](modules/agentAccess.md)
788. [useAgentAccess](modules/useAgentAccess.md)
789. [apiError](modules/apiError.md)
790. [QueryState](modules/QueryState.md)
791. [taskEditorContract](modules/taskEditorContract.md)
792. [TaskBriefEditor](modules/TaskBriefEditor.md)
793. [TaskBriefEditor.test](modules/TaskBriefEditor.test.md)
794. [TriageDraftPreview](modules/TriageDraftPreview.md)
795. [MutationSuccessFeedback](modules/MutationSuccessFeedback.md)
796. [mutationFeedback.test](modules/mutationFeedback.test.md)
797. [adminAccess](modules/adminAccess.md)
798. [OperatorIdentityNotice](modules/OperatorIdentityNotice.md)
799. [useAdminAccess](modules/useAdminAccess.md)
800. [api](modules/api.md)
801. [identityService](modules/identityService.md)
802. [NativeConnectionPage](modules/NativeConnectionPage.md)
803. [NativeConnectionPage.test](modules/NativeConnectionPage.test.md)
804. [adminAccessService](modules/adminAccessService.md)
805. [AdminAccessPanel](modules/AdminAccessPanel.md)
806. [AdminAccessGate](modules/AdminAccessGate.md)
807. [AdminAccessGate.test](modules/AdminAccessGate.test.md)
808. [agentService](modules/agentService.md)
809. [useAgentTeamReadiness](modules/useAgentTeamReadiness.md)
810. [useWaitingAgents](modules/useWaitingAgents.md)
811. [agentService.test](modules/agentService.test.md)
812. [deliveryMetricsService](modules/deliveryMetricsService.md)
813. [discussionService](modules/discussionService.md)
814. [emailSettingsService](modules/emailSettingsService.md)
815. [executionUsageService](modules/executionUsageService.md)
816. [ganttService](modules/ganttService.md)
817. [githubService](modules/githubService.md)
818. [GitHubSettingsPanel](modules/GitHubSettingsPanel.md)
819. [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md)
820. [labelService](modules/labelService.md)
821. [LabelSelector](modules/LabelSelector.md)
822. [outboundWebhookService](modules/outboundWebhookService.md)
823. [planShareService](modules/planShareService.md)
824. [planningInputService](modules/planningInputService.md)
825. [usePlanningObservation](modules/usePlanningObservation.md)
826. [PlanningInputBoundary](modules/PlanningInputBoundary.md)
827. [PlanningInputBoundary.test](modules/PlanningInputBoundary.test.md)
828. [calendarService](modules/calendarService.md)
829. [WorkCalendarSettings](modules/WorkCalendarSettings.md)
830. [InteractiveCalendar.test](modules/InteractiveCalendar.test.md)
831. [WorkCalendarSettings.test](modules/WorkCalendarSettings.test.md)
832. [PersonCapacity](modules/PersonCapacity.md)
833. [PersonCapacity.test](modules/PersonCapacity.test.md)
834. [exportService](modules/exportService.md)
835. [IterationImportDialog](modules/IterationImportDialog.md)
836. [iterationService](modules/iterationService.md)
837. [usePlanningNavigationSummary](modules/usePlanningNavigationSummary.md)
838. [planProgress.test](modules/planProgress.test.md)
839. [planningNavigationInvalidation](modules/planningNavigationInvalidation.md)
840. [planningNavigationInvalidation.test](modules/planningNavigationInvalidation.test.md)
841. [useWorkScope](modules/useWorkScope.md)
842. [useAnalyticsScope](modules/useAnalyticsScope.md)
843. [useWorkScope.test](modules/useWorkScope.test.md)
844. [workspaceQueryPolicy](modules/workspaceQueryPolicy.md)
845. [IdentityProvider](modules/IdentityProvider.md)
846. [AdminAccessPanel.test](modules/AdminAccessPanel.test.md)
847. [useLiveWindow.test](modules/useLiveWindow.test.md)
848. [workspaceQueryPolicy.test](modules/workspaceQueryPolicy.test.md)
849. [planningInputService.test](modules/planningInputService.test.md)
850. [projectService](modules/projectService.md)
851. [AddMilestoneModal](modules/AddMilestoneModal.md)
852. [SetDatesPopover](modules/SetDatesPopover.md)
853. [CreateProjectModal](modules/CreateProjectModal.md)
854. [FirstRunLanding](modules/FirstRunLanding.md)
855. [useFirstRunProgress](modules/useFirstRunProgress.md)
856. [useGetStarted](modules/useGetStarted.md)
857. [useNextSetupAction](modules/useNextSetupAction.md)
858. [NextStepEmptyState](modules/NextStepEmptyState.md)
859. [NextStepEmptyState.test](modules/NextStepEmptyState.test.md)
860. [releaseService](modules/releaseService.md)
861. [requestSourceService](modules/requestSourceService.md)
862. [savedViewService](modules/savedViewService.md)
863. [schedulingRulesService](modules/schedulingRulesService.md)
864. [sessionService](modules/sessionService.md)
865. [snapshotService](modules/snapshotService.md)
866. [snapshotVersions.test](modules/snapshotVersions.test.md)
867. [systemSettingsService](modules/systemSettingsService.md)
868. [InterfaceLanguageSettings](modules/InterfaceLanguageSettings.md)
869. [SystemLanguageProvider](modules/SystemLanguageProvider.md)
870. [taskService](modules/taskService.md)
871. [DeliveryDependencies](modules/DeliveryDependencies.md)
872. [DeliveryDependencies.test](modules/DeliveryDependencies.test.md)
873. [ImportTasksModal](modules/ImportTasksModal.md)
874. [MetricCount](modules/MetricCount.md)
875. [TaskContextSummary](modules/TaskContextSummary.md)
876. [TaskDependencySelector](modules/TaskDependencySelector.md)
877. [TaskMergeDialog](modules/TaskMergeDialog.md)
878. [TaskOwnerAcceptance](modules/TaskOwnerAcceptance.md)
879. [TaskPostponeForm](modules/TaskPostponeForm.md)
880. [TaskRecordProvenance](modules/TaskRecordProvenance.md)
881. [TaskTextEditorModal](modules/TaskTextEditorModal.md)
882. [TaskTextEditorModal.test](modules/TaskTextEditorModal.test.md)
883. [taskEditorSnapshot](modules/taskEditorSnapshot.md)
884. [useAgentRowFacts](modules/useAgentRowFacts.md)
885. [useTaskReviewer](modules/useTaskReviewer.md)
886. [TaskReviewer](modules/TaskReviewer.md)
887. [TriageActionModal](modules/TriageActionModal.md)
888. [overviewBacklog](modules/overviewBacklog.md)
889. [taskDependencyVersions.test](modules/taskDependencyVersions.test.md)
890. [teamService](modules/teamService.md)
891. [TeamForm](modules/TeamForm.md)
892. [TeamForm.test](modules/TeamForm.test.md)
893. [capacityMutations](modules/capacityMutations.md)
894. [PlanQuickAddCapacity](modules/PlanQuickAddCapacity.md)
895. [PlanQuickAddCapacity.test](modules/PlanQuickAddCapacity.test.md)
896. [GanttBarInputs](modules/GanttBarInputs.md)
897. [AssigneePicker](modules/AssigneePicker.md)
898. [useTaskRowEdits](modules/useTaskRowEdits.md)
899. [useIterationRowData](modules/useIterationRowData.md)
900. [useTaskAssigneeDisplay](modules/useTaskAssigneeDisplay.md)
901. [TaskAssigneeDisplay](modules/TaskAssigneeDisplay.md)
902. [ImportTeamModal](modules/ImportTeamModal.md)
903. [ImportTeamModal.test](modules/ImportTeamModal.test.md)
904. [VacationCsvImport](modules/VacationCsvImport.md)
905. [sampleProject](modules/sampleProject.md)
906. [SampleProjectAction](modules/SampleProjectAction.md)
907. [LocalProfilePicker](modules/LocalProfilePicker.md)
908. [GetStartedPanel](modules/GetStartedPanel.md)
909. [AccountMenu](modules/AccountMenu.md)
910. [UserSessionBadge](modules/UserSessionBadge.md)
911. [UserSessionBadge.test](modules/UserSessionBadge.test.md)
912. [IdentityProvider.test](modules/IdentityProvider.test.md)
913. [usePlanScheduleWorkloads](modules/usePlanScheduleWorkloads.md)
914. [templateService](modules/templateService.md)
915. [TemplateLabelSettings](modules/TemplateLabelSettings.md)
916. [TemplateLabelSettings.test](modules/TemplateLabelSettings.test.md)
917. [timeEntryService](modules/timeEntryService.md)
918. [useTimeEntries](modules/useTimeEntries.md)
919. [timeEntryService.test](modules/timeEntryService.test.md)
920. [triageService](modules/triageService.md)
921. [AppSidebar](modules/AppSidebar.md)
922. [AppSidebar.planProgress.test](modules/AppSidebar.planProgress.test.md)
923. [AppSidebar.test](modules/AppSidebar.test.md)
924. [QuickCapture](modules/QuickCapture.md)
925. [QuickCapture.test](modules/QuickCapture.test.md)
926. [AssigneeRecommendationsPanel](modules/AssigneeRecommendationsPanel.md)
927. [usePlanningReadiness](modules/usePlanningReadiness.md)
928. [usePlanningReadiness.test](modules/usePlanningReadiness.test.md)
929. [planningScope.test](modules/planningScope.test.md)
930. [workspaceApi](modules/workspaceApi.md)
931. [pageChrome.test](modules/pageChrome.test.md)
932. [apiError.routing.test](modules/apiError.routing.test.md)
933. [copyText](modules/copyText.md)
934. [focusLifecycle](modules/focusLifecycle.md)
935. [focusLifecycle.test](modules/focusLifecycle.test.md)
936. [formatDate](modules/formatDate.md)
937. [DeliveryAnalytics](modules/DeliveryAnalytics.md)
938. [ExecutionUsagePanel](modules/ExecutionUsagePanel.md)
939. [VacationManager](modules/VacationManager.md)
940. [ScheduleExplanationDetails](modules/ScheduleExplanationDetails.md)
941. [IterationForm](modules/IterationForm.md)
942. [IterationEditorDrawer](modules/IterationEditorDrawer.md)
943. [IterationForm.test](modules/IterationForm.test.md)
944. [ScopeBar](modules/ScopeBar.md)
945. [DeliveryAnalytics.test](modules/DeliveryAnalytics.test.md)
946. [ScopeBar.test](modules/ScopeBar.test.md)
947. [NotificationsPanel](modules/NotificationsPanel.md)
948. [PlanIterationCheckpoint](modules/PlanIterationCheckpoint.md)
949. [PlanShareSection](modules/PlanShareSection.md)
950. [PlanReviewSection](modules/PlanReviewSection.md)
951. [PlanShareSection.test](modules/PlanShareSection.test.md)
952. [ProjectIterationsSection](modules/ProjectIterationsSection.md)
953. [ConnectedReadersPanel](modules/ConnectedReadersPanel.md)
954. [ConnectedReadersPanel.test](modules/ConnectedReadersPanel.test.md)
955. [GitHubReconciliationPanel](modules/GitHubReconciliationPanel.md)
956. [GitHubReconciliationPanel.test](modules/GitHubReconciliationPanel.test.md)
957. [TaskDiscussion](modules/TaskDiscussion.md)
958. [TaskDiscussion.test](modules/TaskDiscussion.test.md)
959. [TaskPostponementPanel](modules/TaskPostponementPanel.md)
960. [TaskReviewHistory](modules/TaskReviewHistory.md)
961. [TaskReviewHistory.test](modules/TaskReviewHistory.test.md)
962. [TimeEntriesPanel](modules/TimeEntriesPanel.md)
963. [TimeEntriesReport](modules/TimeEntriesReport.md)
964. [TimeEntriesReport.test](modules/TimeEntriesReport.test.md)
965. [TimeEntriesPanel.test](modules/TimeEntriesPanel.test.md)
966. [ModelCatalog](modules/ModelCatalog.md)
967. [RuntimeIdentity](modules/RuntimeIdentity.md)
968. [AgentManifestWorkflow](modules/AgentManifestWorkflow.md)
969. [AgentManifestWorkflow.test](modules/AgentManifestWorkflow.test.md)
970. [ConnectionSteps](modules/ConnectionSteps.md)
971. [ConnectionSteps.test](modules/ConnectionSteps.test.md)
972. [TeamProfileManager](modules/TeamProfileManager.md)
973. [TeamDirectory](modules/TeamDirectory.md)
974. [TeamProfileManager.test](modules/TeamProfileManager.test.md)
975. [TriageRow](modules/TriageRow.md)
976. [TriageList](modules/TriageList.md)
977. [TriageList.test](modules/TriageList.test.md)
978. [TriageSuggestions](modules/TriageSuggestions.md)
979. [planEvidence](modules/planEvidence.md)
980. [PlanSharePage](modules/PlanSharePage.md)
981. [PlanSharePage.test](modules/PlanSharePage.test.md)
982. [scopedPageRender.test](modules/scopedPageRender.test.md)
983. [graphLimitError](modules/graphLimitError.md)
984. [modelRouting](modules/modelRouting.md)
985. [RoutingCandidateComparison](modules/RoutingCandidateComparison.md)
986. [RoutingCandidateComparison.test](modules/RoutingCandidateComparison.test.md)
987. [ConnectAgentSteps](modules/ConnectAgentSteps.md)
988. [ConnectAgentSteps.test](modules/ConnectAgentSteps.test.md)
989. [modelRouting.test](modules/modelRouting.test.md)
990. [protectedQueries](modules/protectedQueries.md)
991. [AssignedAgentsSummary](modules/AssignedAgentsSummary.md)
992. [AssignedAgentsSummary.test](modules/AssignedAgentsSummary.test.md)
993. [TaskRoutingPanel](modules/TaskRoutingPanel.md)
994. [TaskRoutingPanel.test](modules/TaskRoutingPanel.test.md)
995. [AgentAccessPanel](modules/AgentAccessPanel.md)
996. [AgentAccessPanel.test](modules/AgentAccessPanel.test.md)
997. [EmailSettingsPanel](modules/EmailSettingsPanel.md)
998. [EmailSettingsPanel.test](modules/EmailSettingsPanel.test.md)
999. [OutboundWebhooksPanel](modules/OutboundWebhooksPanel.md)
1000. [OutboundWebhooksPanel.test](modules/OutboundWebhooksPanel.test.md)
1001. [QualificationKeysPanel](modules/QualificationKeysPanel.md)
1002. [QualificationKeysPanel.test](modules/QualificationKeysPanel.test.md)
1003. [RuntimeConfigSettings](modules/RuntimeConfigSettings.md)
1004. [RuntimeConfigSettings.test](modules/RuntimeConfigSettings.test.md)
1005. [SchedulingRulesSettings](modules/SchedulingRulesSettings.md)
1006. [SchedulingRulesSettings.test](modules/SchedulingRulesSettings.test.md)
1007. [PipelineTaskEvidence](modules/PipelineTaskEvidence.md)
1008. [usePipeline](modules/usePipeline.md)
1009. [AgentModelAdministration](modules/AgentModelAdministration.md)
1010. [PipelineTaskEvidence.test](modules/PipelineTaskEvidence.test.md)
1011. [TeamPage](modules/TeamPage.md)
1012. [AgentModelAdministration.test](modules/AgentModelAdministration.test.md)
1013. [IdentityProvider.keepRoute.test](modules/IdentityProvider.keepRoute.test.md)
1014. [TeamPage.test](modules/TeamPage.test.md)
1015. [TeamPage.transport.test](modules/TeamPage.transport.test.md)
1016. [routingCheck](modules/routingCheck.md)
1017. [RoutingCheckNotice](modules/RoutingCheckNotice.md)
1018. [TaskBulkOperationsPanel](modules/TaskBulkOperationsPanel.md)
1019. [TaskBulkOperationsPanel.test](modules/TaskBulkOperationsPanel.test.md)
1020. [TaskBulkReassign.test](modules/TaskBulkReassign.test.md)
1021. [TaskReassign](modules/TaskReassign.md)
1022. [TaskRoutingSummary](modules/TaskRoutingSummary.md)
1023. [TaskSelectionBar](modules/TaskSelectionBar.md)
1024. [safeUrl](modules/safeUrl.md)
1025. [RequestSourceLinksPanel](modules/RequestSourceLinksPanel.md)
1026. [ProjectRequestsTab](modules/ProjectRequestsTab.md)
1027. [RequestSourceLinksPanel.test](modules/RequestSourceLinksPanel.test.md)
1028. [TaskEvidenceHistory](modules/TaskEvidenceHistory.md)
1029. [TaskEvidenceHistory.test](modules/TaskEvidenceHistory.test.md)
1030. [TaskTimelinePanel](modules/TaskTimelinePanel.md)
1031. [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md)
1032. [TriageDetailPanel](modules/TriageDetailPanel.md)
1033. [TriageConvertSource](modules/TriageConvertSource.md)
1034. [ConvertTriageDrawer](modules/ConvertTriageDrawer.md)
1035. [singleKeyShortcutPreference](modules/singleKeyShortcutPreference.md)
1036. [useSingleKeyShortcutPreference](modules/useSingleKeyShortcutPreference.md)
1037. [ContextHelp](modules/ContextHelp.md)
1038. [AppTopNav](modules/AppTopNav.md)
1039. [AppTopNav.test](modules/AppTopNav.test.md)
1040. [ContextHelp.test](modules/ContextHelp.test.md)
1041. [shellViewport.test](modules/shellViewport.test.md)
1042. [AccountMenu.test](modules/AccountMenu.test.md)
1043. [useSingleKeyShortcutPreference.test](modules/useSingleKeyShortcutPreference.test.md)
1044. [SettingsPage](modules/SettingsPage.md)
1045. [SettingsPage.calendar.test](modules/SettingsPage.calendar.test.md)
1046. [SettingsPage.labels.test](modules/SettingsPage.labels.test.md)
1047. [SettingsPage.readOnlyPanels.test](modules/SettingsPage.readOnlyPanels.test.md)
1048. [SettingsPage.unlock.test](modules/SettingsPage.unlock.test.md)
1049. [taskFilterDefaults](modules/taskFilterDefaults.md)
1050. [TaskFiltersBar](modules/TaskFiltersBar.md)
1051. [TaskFiltersBar.test](modules/TaskFiltersBar.test.md)
1052. [taskViewParams](modules/taskViewParams.md)
1053. [taskViewParams.test](modules/taskViewParams.test.md)
1054. [taskViewState](modules/taskViewState.md)
1055. [savedViewState](modules/savedViewState.md)
1056. [useSavedViewManager](modules/useSavedViewManager.md)
1057. [savedViewState.test](modules/savedViewState.test.md)
1058. [taskFilters](modules/taskFilters.md)
1059. [taskFilters.test](modules/taskFilters.test.md)
1060. [taskState](modules/taskState.md)
1061. [ReleaseForm](modules/ReleaseForm.md)
1062. [KanbanStoppedLane](modules/KanbanStoppedLane.md)
1063. [PagedTaskBrowser](modules/PagedTaskBrowser.md)
1064. [PagedTaskBrowser.test](modules/PagedTaskBrowser.test.md)
1065. [StatusChangeControl](modules/StatusChangeControl.md)
1066. [TaskSupersedeForm](modules/TaskSupersedeForm.md)
1067. [TaskWorkPanel](modules/TaskWorkPanel.md)
1068. [TaskOwnerAcceptance.test](modules/TaskOwnerAcceptance.test.md)
1069. [TaskPostponement.test](modules/TaskPostponement.test.md)
1070. [TaskReadView](modules/TaskReadView.md)
1071. [TaskReadView.brief.test](modules/TaskReadView.brief.test.md)
1072. [TaskReadView.dispatch.test](modules/TaskReadView.dispatch.test.md)
1073. [TaskReadView.operatorKey.test](modules/TaskReadView.operatorKey.test.md)
1074. [TaskReadView.test](modules/TaskReadView.test.md)
1075. [TaskReassign.test](modules/TaskReassign.test.md)
1076. [TaskRefusalNextSteps.test](modules/TaskRefusalNextSteps.test.md)
1077. [TaskWorkPanel.test](modules/TaskWorkPanel.test.md)
1078. [taskSearchResults](modules/taskSearchResults.md)
1079. [CommandMenu](modules/CommandMenu.md)
1080. [AppShell](modules/AppShell.md)
1081. [App](modules/App.md)
1082. [App.legacyRoutes.test](modules/App.legacyRoutes.test.md)
1083. [AppShell.test](modules/AppShell.test.md)
1084. [CommandMenu.test](modules/CommandMenu.test.md)
1085. [taskStateChip](modules/taskStateChip.md)
1086. [KanbanCard](modules/KanbanCard.md)
1087. [KanbanColumn](modules/KanbanColumn.md)
1088. [KanbanColumn.test](modules/KanbanColumn.test.md)
1089. [TaskRow](modules/TaskRow.md)
1090. [StoppedWork.test](modules/StoppedWork.test.md)
1091. [TaskRow.test](modules/TaskRow.test.md)
1092. [src_main](modules/src_main.md)
1093. [SettingsPage.test](modules/SettingsPage.test.md)
1094. [accessibilityInvariants.test](modules/accessibilityInvariants.test.md)
1095. [teamMemberLabels](modules/teamMemberLabels.md)
1096. [InitiativeForm](modules/InitiativeForm.md)
1097. [InitiativeGroupHeader](modules/InitiativeGroupHeader.md)
1098. [RoadmapView](modules/RoadmapView.md)
1099. [RoadmapView.test](modules/RoadmapView.test.md)
1100. [sampleProject.test](modules/sampleProject.test.md)
1101. [templateDefaults](modules/templateDefaults.md)
1102. [ProjectForm](modules/ProjectForm.md)
1103. [ProjectForm.test](modules/ProjectForm.test.md)
1104. [TaskForm](modules/TaskForm.md)
1105. [AssigneePicker.test](modules/AssigneePicker.test.md)
1106. [GuardedTaskDrawer](modules/GuardedTaskDrawer.md)
1107. [BacklogPanel](modules/BacklogPanel.md)
1108. [CurrentTaskDrawer.test](modules/CurrentTaskDrawer.test.md)
1109. [TaskEditorDrawer](modules/TaskEditorDrawer.md)
1110. [TaskEditDrawer](modules/TaskEditDrawer.md)
1111. [GanttChart](modules/GanttChart.md)
1112. [GanttChart.test](modules/GanttChart.test.md)
1113. [TaskEditDrawer.test](modules/TaskEditDrawer.test.md)
1114. [ProjectTaskTree](modules/ProjectTaskTree.md)
1115. [ProjectTasksTab](modules/ProjectTasksTab.md)
1116. [ProjectTaskTree.test](modules/ProjectTaskTree.test.md)
1117. [TaskEditorDrawer.flow.test](modules/TaskEditorDrawer.flow.test.md)
1118. [TaskEditorDrawer.test](modules/TaskEditorDrawer.test.md)
1119. [TaskForm.test](modules/TaskForm.test.md)
1120. [TaskFormSections.test](modules/TaskFormSections.test.md)
1121. [CreateTriageDrawer](modules/CreateTriageDrawer.md)
1122. [GanttPage](modules/GanttPage.md)
1123. [GanttPage.test](modules/GanttPage.test.md)
1124. [MyWorkPage](modules/MyWorkPage.md)
1125. [MyWorkPage.test](modules/MyWorkPage.test.md)
1126. [TriagePage](modules/TriagePage.md)
1127. [TriagePage.test](modules/TriagePage.test.md)
1128. [ganttChrome.test](modules/ganttChrome.test.md)
1129. [visibleWork](modules/visibleWork.md)
1130. [KanbanBoard](modules/KanbanBoard.md)
1131. [KanbanBoard.stopped.test](modules/KanbanBoard.stopped.test.md)
1132. [KanbanBoard.test](modules/KanbanBoard.test.md)
1133. [TaskList](modules/TaskList.md)
1134. [TaskList.test](modules/TaskList.test.md)
1135. [overviewSignals](modules/overviewSignals.md)
1136. [PipelineView](modules/PipelineView.md)
1137. [assigneeDisplay.test](modules/assigneeDisplay.test.md)
1138. [overviewSignals.test](modules/overviewSignals.test.md)
1139. [TasksPage](modules/TasksPage.md)
1140. [backlogScope.test](modules/backlogScope.test.md)
1141. [TasksPage.board.test](modules/TasksPage.board.test.md)
1142. [TasksPage.pipeline.test](modules/TasksPage.pipeline.test.md)
1143. [TasksPage.test](modules/TasksPage.test.md)
1144. [TasksPage.toolbar.test](modules/TasksPage.toolbar.test.md)
1145. [visibleWork.test](modules/visibleWork.test.md)
1146. [workNumbers](modules/workNumbers.md)
1147. [OnTrackSummary](modules/OnTrackSummary.md)
1148. [StatusDistribution](modules/StatusDistribution.md)
1149. [IterationOutlook.test](modules/IterationOutlook.test.md)
1150. [CapacityTable](modules/CapacityTable.md)
1151. [TeamList](modules/TeamList.md)
1152. [CapacitySection](modules/CapacitySection.md)
1153. [CapacitySection.test](modules/CapacitySection.test.md)
1154. [IterationCapacityLine](modules/IterationCapacityLine.md)
1155. [TeamList.test](modules/TeamList.test.md)
1156. [IterationList](modules/IterationList.md)
1157. [AllIterationsDrawer](modules/AllIterationsDrawer.md)
1158. [AllIterationsDrawer.test](modules/AllIterationsDrawer.test.md)
1159. [PlanBlockersSection](modules/PlanBlockersSection.md)
1160. [PlanIterationDrawers](modules/PlanIterationDrawers.md)
1161. [PlanScheduleSection](modules/PlanScheduleSection.md)
1162. [PlanWorkSection](modules/PlanWorkSection.md)
1163. [projectDetailShared](modules/projectDetailShared.md)
1164. [MilestoneFormDrawer](modules/MilestoneFormDrawer.md)
1165. [MilestonesSection](modules/MilestonesSection.md)
1166. [PostUpdateDrawer](modules/PostUpdateDrawer.md)
1167. [ProjectHeaderFields](modules/ProjectHeaderFields.md)
1168. [ProjectReleasesTab](modules/ProjectReleasesTab.md)
1169. [ProjectSummaryTab](modules/ProjectSummaryTab.md)
1170. [ProjectUpdatesTab](modules/ProjectUpdatesTab.md)
1171. [WorkMetricsLine](modules/WorkMetricsLine.md)
1172. [StoppedWorkCounts.test](modules/StoppedWorkCounts.test.md)
1173. [MetricCount.test](modules/MetricCount.test.md)
1174. [planningLinks.test](modules/planningLinks.test.md)
1175. [AnalyticsPage](modules/AnalyticsPage.md)
1176. [ExecutionUsagePanel.test](modules/ExecutionUsagePanel.test.md)
1177. [scopedPages.test](modules/scopedPages.test.md)
1178. [AnalyticsPage.test](modules/AnalyticsPage.test.md)
1179. [OverviewPage](modules/OverviewPage.md)
1180. [GetStartedPanel.test](modules/GetStartedPanel.test.md)
1181. [OverviewPage.test](modules/OverviewPage.test.md)
1182. [PlanPage](modules/PlanPage.md)
1183. [planProgressPlacement.test](modules/planProgressPlacement.test.md)
1184. [GetStartedFlow.test](modules/GetStartedFlow.test.md)
1185. [PlanIterations.test](modules/PlanIterations.test.md)
1186. [PlanPage.test](modules/PlanPage.test.md)
1187. [ProjectDetailPage](modules/ProjectDetailPage.md)
1188. [ProjectDetailPage.test](modules/ProjectDetailPage.test.md)
1189. [ProjectReleaseDetailPage](modules/ProjectReleaseDetailPage.md)
1190. [ProjectReleaseDetailPage.test](modules/ProjectReleaseDetailPage.test.md)
1191. [ProjectsPage](modules/ProjectsPage.md)
1192. [ProjectsPage.test](modules/ProjectsPage.test.md)
1193. [destinationEmptyStates.test](modules/destinationEmptyStates.test.md)
1194. [vite.config](modules/vite.config.md)
1195. [vitest.config](modules/vitest.config.md)
1196. [create_agent_actor](modules/create_agent_actor.md)
1197. [generate_workchord_keys](modules/generate_workchord_keys.md)
1198. [setup_agent_team](modules/setup_agent_team.md)
1199. [build_agent_skills](modules/build_agent_skills.md)
1200. [build_frontend_image_identity](modules/build_frontend_image_identity.md)
1201. [android_qualification](modules/android_qualification.md)
1202. [android_web_peer](modules/android_web_peer.md)
1203. [apt_runtime](modules/apt_runtime.md)
1204. [browser_performance](modules/browser_performance.md)
1205. [browser_planning_inputs](modules/browser_planning_inputs.md)
1206. [browser_worker](modules/browser_worker.md)
1207. [browser_managed_work](modules/browser_managed_work.md)
1208. [browser_write_readback](modules/browser_write_readback.md)
1209. [check_markdown_links](modules/check_markdown_links.md)
1210. [check_model_aware_routing_closeout](modules/check_model_aware_routing_closeout.md)
1211. [check_postgresql_documentation](modules/check_postgresql_documentation.md)
1212. [ci_runtime](modules/ci_runtime.md)
1213. [classify_change_scope](modules/classify_change_scope.md)
1214. [installed_wheel_postgresql_qualification](modules/installed_wheel_postgresql_qualification.md)
1215. [postgres_runtime](modules/postgres_runtime.md)
1216. [qualify_iteration_job](modules/qualify_iteration_job.md)
1217. [run_android_checks](modules/run_android_checks.md)
1218. [run_disposable_checks](modules/run_disposable_checks.md)
1219. [select_backend_tests](modules/select_backend_tests.md)
1220. [serve_disposable_api](modules/serve_disposable_api.md)
1221. [serve_disposable_oidc](modules/serve_disposable_oidc.md)
1222. [test_apt_runtime](modules/test_apt_runtime.md)
1223. [test_check_markdown_links](modules/test_check_markdown_links.md)
1224. [test_ci_runtime](modules/test_ci_runtime.md)
1225. [test_classify_change_scope](modules/test_classify_change_scope.md)
1226. [test_native_runtimes](modules/test_native_runtimes.md)
1227. [test_select_backend_tests](modules/test_select_backend_tests.md)
1228. [test_wiki_lock_root_preflight](modules/test_wiki_lock_root_preflight.md)
1229. [wiki_lock_root_preflight](modules/wiki_lock_root_preflight.md)
1230. [generate_agent_team_contract](modules/generate_agent_team_contract.md)
1231. [generate_agent_team_report_contract](modules/generate_agent_team_report_contract.md)
1232. [generate_client_contract](modules/generate_client_contract.md)
1233. [generate_mobile_contract_fixtures](modules/generate_mobile_contract_fixtures.md)
1234. [load_common](modules/load_common.md)
1235. [collect](modules/collect.md)
1236. [result](modules/result.md)
1237. [compare](modules/compare.md)
1238. [finalize](modules/finalize.md)
1239. [qualify](modules/qualify.md)
1240. [resilience](modules/resilience.md)
1241. [run](modules/run.md)
1242. [seal](modules/seal.md)
1243. [seed](modules/seed.md)
1244. [source_binding](modules/source_binding.md)
1245. [local_baseline](modules/local_baseline.md)
1246. [service_worksets](modules/service_worksets.md)
1247. [export_acceptance_artifacts](modules/export_acceptance_artifacts.md)
1248. [isolated_rehearsal](modules/isolated_rehearsal.md)
1249. [seed_adoption_env](modules/seed_adoption_env.md)
1250. [write_deployment_record](modules/write_deployment_record.md)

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
| [GitHubSettingsPanel.test](modules/GitHubSettingsPanel.test.md) | `githubServiceMock = hoisted`, `mock`, `describe` |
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
| [TaskTimelinePanel.test](modules/TaskTimelinePanel.test.md) | `taskServiceMock = hoisted`, `mock`, `mock`, `describe` |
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
| [workQueryFreshness.test](modules/workQueryFreshness.test.md) | `cases = flatMap`, `it.each(cases)` |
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
