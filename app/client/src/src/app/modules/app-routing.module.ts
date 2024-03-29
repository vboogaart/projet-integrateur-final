import { NgModule } from '@angular/core';
import { Router, RouterModule, Routes } from '@angular/router';
import { HomepageComponent } from '../pages/homepage/homepage.component';
import { __Routes } from '@app/classes/routes';
import { DashboardComponent } from '@app/pages/dashboard/dashboard.component';
import { AuthGuard } from '@app/services/guards/auth.guard';

const routes: Routes = [
  { path: '', redirectTo: __Routes.DASHBOARD, pathMatch: 'full' },
  { path: __Routes.LOGIN, component: HomepageComponent },
  { path: __Routes.DASHBOARD, component: DashboardComponent, canActivate: [AuthGuard]},
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule {
  constructor(private readonly router: Router) { }

  navigate(to: string): void {
    this.router.navigate([to]);
  }
}
